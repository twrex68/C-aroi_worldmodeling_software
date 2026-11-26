"""Read only the official geological archive members needed on the Chéran reach."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import io
import json
import re
import subprocess
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit

from world_model.evidence.sq21.acquire import digest, read

HERE = Path(__file__).resolve().parent
CURL = "C:/Windows/System32/curl.exe"


def request(url, maximum, flags=()):
    result = subprocess.run([CURL, "--silent", "--show-error", "--fail", "--proto", "=https",
                             "--connect-timeout", "8", "--max-time", "27", "--max-filesize", str(maximum),
                             *flags, url], capture_output=True, check=False)
    if result.returncode:
        raise IOError(result.stderr.decode("utf8", "replace"))
    return result.stdout


class Remote(io.RawIOBase):
    def __init__(self,url,old=None):
        self.url,self.old,self.pos=url,old,0
        data=request(url,80000,("--range","0-0","--dump-header","-"))
        header,body=data.rsplit(b"\r\n\r\n",1)
        match=re.search(rb"(?i)content-range:\s*bytes 0-0/(\d+)",header)
        if not match or len(body)!=1:
            raise IOError("Server did not return a one-byte 206 response")
        self.length=int(match[1])
        self.old_n=old.stat().st_size if old else 0
        self.calls=0
        self.bytes=0

    def seek(self,offset,whence=0):
        self.pos=offset+(0,self.pos,self.length)[whence]
        if self.pos<0:
            raise OSError("Range starts before archive")
        return self.pos

    def seekable(self):
        return True

    def tell(self):
        return self.pos

    def block(self,interval):
        start,end=interval
        if end<=self.old_n:
            with self.old.open("rb") as stream:
                stream.seek(start)
                return stream.read(end-start)
        data=request(self.url,end-start,("--range",f"{start}-{end-1}","--dump-header","-"))
        header,sep,body=data.partition(b"\r\n\r\n")
        if b" 200 Connection established" in header and b"HTTP/" in body[:8]:
            header,sep,body=body.partition(b"\r\n\r\n")
        expected=f"bytes {start}-{end-1}/{self.length}".encode()
        if expected not in header or len(body)!=end-start:
            raise IOError("Unexpected HTTP range response")
        return body

    def read(self,size=-1):
        end=self.length if size<0 else min(self.length,self.pos+size)
        if end<=self.pos:
            return b""
        step=1_000_000
        parts=[(i,min(end,i+step)) for i in range(self.pos,end,step)]
        self.calls+=len(parts)
        self.bytes+=end-self.pos
        with ThreadPoolExecutor(max_workers=4) as pool:
            out=b"".join(pool.map(self.block,parts))
        self.pos=end
        return out


def members(row, root, out, remaining):
    old=root/row["path"] if row.get("path") else None
    if old:
        assert digest(old)==row["sha256"]
    obj=Remote(row["url"],old)
    dest=out/(row["key"]+".zip")
    receipt=[]
    with zipfile.ZipFile(obj) as original:
        (out/(row["key"]+"_members.json")).write_text(json.dumps(
            [[v.filename,v.compress_size,v.file_size] for v in original.infolist()],indent=2),encoding="utf8")
        wanted=[v for v in original.infolist() if any(k in Path(v.filename).stem.upper() for k in ("FGEOL","FORMATION","STRUCT"))
                and Path(v.filename).suffix.lower() in (".shp",".shx",".prj",".dbf",".cpg")]
        if not any(v.filename.lower().endswith(".shp") for v in wanted):
            raise IOError("No formation or structural shapefiles in directory")
        total=sum(v.compress_size for v in wanted)
        if total*1.25+100000 > remaining:
            raise IOError(f"Source member set of {total} compressed bytes exceeds remaining ceiling")
        with zipfile.ZipFile(dest,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=6) as clipped:
            for entry in wanted:
                # ZipFile checks the provider member CRC on read, including reused partial bytes.
                data=original.read(entry)
                clipped.writestr(entry.filename,data)
                receipt.append(dict(name=entry.filename,header_offset=entry.header_offset,
                                    provider_crc32=entry.CRC,uncompressed=len(data)))
                if dest.stat().st_size>remaining:
                    raise IOError("Archive allowance exceeded")
    return dest,dict(original_archive_bytes=obj.length,members_crc_checked=receipt,
                     range_blocks=obj.calls,read_bytes_including_local=obj.bytes)


def dates(row,out):
    parts=urlsplit(row["url"])
    options=dict(parse_qsl(parts.query))
    endpoint=parts.scheme+"://"+parts.netloc+parts.path
    describe={k:v for k,v in options.items() if k in ("service","typeNames","version")}
    describe["request"]="DescribeFeatureType"
    schema=request(endpoint+"?"+urlencode(describe),700000)
    (out/"mosaic_schema.xml").write_bytes(schema)
    properties=[v.get("name") for v in ET.fromstring(schema).iter() if "name" in v.attrib and
                any(p in v.get("name","").lower() for p in ("date","annee","millesime","edition","pva"))]
    if not properties:
        raise IOError("No date fields in provider feature type")
    options["propertyName"]=",".join(properties)
    url=endpoint+"?"+urlencode(options)
    body=request(url,700000)
    data=json.loads(body)
    assert data["numberReturned"]==data["numberMatched"] and data["features"]
    target=out/"mosaic_dates.json"
    target.write_bytes(body)
    return target,dict(url=url,format="acquisition_date_table",editions=[f["properties"] for f in data["features"]],
                       meaning="Dates of all mosaic units intersecting the one reach query; no claim of point-local identification across differing dates.")


def recover(root,out):
    release=read(HERE/"ACQUISITION_RELEASE.json")
    assert release["decision"]=="D-64" and "Chéran" in release["site"]
    first=read(HERE/"acquire_r1/out/ACQUISITION.json")
    records=[]
    for row in first["responses"]:
        if row["key"] not in ("charm_74","charm_73","ortho_mosaic_dates"):
            continue
        new={k:v for k,v in row.items() if k not in ("failure","path","sha256","bytes","status")}
        try:
            if row["key"]=="ortho_mosaic_dates":
                file,metadata=dates(row,out)
            else:
                remaining=130_000_000-sum(p.stat().st_size for p in out.iterdir() if p.is_file())
                file,metadata=members(row,root,out,remaining)
            new.update(metadata,status="RETAINED",path=file.relative_to(root).as_posix(),bytes=file.stat().st_size,sha256=digest(file))
        except Exception as exc:
            new.update(status="REQUEST_FAILED",failure=f"{type(exc).__name__}: {exc}")
        records.append(new)
        (out/"ACQUISITION.json").write_text(json.dumps(dict(decision="D-64",site="bauges",responses=records,
                  bbox_2154=first["bbox_2154"]),indent=2,ensure_ascii=False)+"\n",encoding="utf8")


if __name__=="__main__":
    p=argparse.ArgumentParser()
    for key in ("root","work","out"):
        p.add_argument("--"+key,type=Path,required=True)
    args=p.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    try:
        recover(args.root,args.out)
    except Exception:
        import traceback
        (args.out/"FAILURE.txt").write_text(traceback.format_exc(),encoding="utf8")
        raise
