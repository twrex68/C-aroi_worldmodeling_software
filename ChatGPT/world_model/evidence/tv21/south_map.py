"""Fetch the southern-bank formation polygons and fault traces of the Chéran reach."""
import argparse
import json
from pathlib import Path
import zipfile
from recover import HERE, Remote, digest, read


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
        wanted=[v for v in original.infolist() if any(k in Path(v.filename).stem.upper() for k in ("S_FGEOL","L_STRUCT"))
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


def recover(root,out):
    release=read(HERE/"ACQUISITION_RELEASE.json")
    assert release["decision"]=="D-64" and "Chéran" in release["site"]
    first=read(HERE/"acquire_r1/out/ACQUISITION.json")
    records=[]
    for row in first["responses"]:
        if row["key"] != "charm_73":
            continue
        new={k:v for k,v in row.items() if k not in ("failure","path","sha256","bytes","status")}
        try:
            file,metadata=members(row,root,out,71000000)
            new.update(metadata,status="RETAINED",path=file.relative_to(root).as_posix(),bytes=file.stat().st_size,sha256=digest(file))
        except Exception as exc:
            new.update(status="REQUEST_FAILED",failure=f"{type(exc).__name__}: {exc}")
        records.append(new)
        (out/"ACQUISITION.json").write_text(json.dumps(dict(decision="D-64",site="bauges",responses=records,
                  bbox_2154=first["bbox_2154"],frozen_measurements_sha256=first["frozen_measurements_sha256"]),indent=2,ensure_ascii=False)+"\n",encoding="utf8")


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
