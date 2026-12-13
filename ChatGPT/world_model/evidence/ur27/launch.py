"""Serve the accepted review and any later edits at the original local address."""
import argparse
from pathlib import Path

from review import ORIGINAL, MANIFEST, accepted_html, adopt, read_manifest, service


def serve(data_dir, port):
    accepted, identity = read_manifest(MANIFEST)
    app = service.serve(data_dir, port, page=ORIGINAL)
    try:
        records, _ = adopt(app.store, accepted, identity)
        app.page = accepted_html(app.page, records)
    except BaseException:
        app.server_close()
        raise
    return app


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data-dir',type=Path,default=service.default_data_dir())
    parser.add_argument('--port',type=int,default=18765)
    args=parser.parse_args()
    with serve(args.data_dir,args.port) as app:
        print(f'Accepted LP reviewer running at http://127.0.0.1:{app.server_port}/',flush=True)
        app.serve_forever()
