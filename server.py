"""Pull verified releases. Keep serving the last good revision during outages."""
import json
import os
import re
import threading
import time
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import boto3
from botocore.config import Config
from botocore.exceptions import ClientError
from bundle import FILES, validate

bucket = "zeta-resources"
url = "https://github.com/zeta-hq/zeta-resources/releases/latest/download/bundle.json"
s3 = boto3.client("s3", endpoint_url=os.environ["S3_ENDPOINT"], region_name="us-east-1",
                  config=Config(s3={"addressing_style":"path"},connect_timeout=4,read_timeout=8,retries={"max_attempts":2}))
current = None
last_poll = last_s3 = failures = 0


def read(key):
    return s3.get_object(Bucket=bucket, Key=key)["Body"].read(1048577)


def write(key, data, mime="application/json"):
    s3.put_object(Bucket=bucket, Key=key, Body=data, ContentType=mime)
    if read(key) != data:
        raise IOError("S3 verification failed")


def load(rev):
    if not re.fullmatch("[a-f0-9]{40}",rev):
        raise ValueError("revision")
    data = json.loads(read(f"v/{rev}/manifest.json"))
    data["files"] = {p: read(f"v/{rev}/{p}").decode() for p in FILES}
    if validate(data) != rev:
        raise ValueError("manifest")
    return data


def publish(data):
    rev = validate(data)
    prefix = f"v/{rev}/"
    try:
        archived = load(rev)
    except ClientError as error:
        if error.response["ResponseMetadata"]["HTTPStatusCode"] != 404:
            raise
        for path, mime in FILES.items():
            write(prefix+path, data["files"][path].encode(), mime)
        manifest = {"version":rev, "sha256":data["sha256"]}
        write(prefix+"manifest.json", json.dumps(manifest).encode())
        archived = load(rev)
    if archived != data:
        raise ValueError("version already exists with different content")
    write("current.txt", rev.encode(), "text/plain")
    return archived


def sync():
    global current, last_s3, last_poll, failures
    while True:
        try:
            if current is None:
                try:
                    current = load(read("current.txt").decode())
                except ClientError as error:
                    if error.response["ResponseMetadata"]["HTTPStatusCode"] != 404:
                        raise
            with urllib.request.urlopen(url,timeout=20) as response:
                raw = response.read(1048577)
            if len(raw)>1048576:
                raise ValueError("oversized release")
            data = json.loads(raw)
            rev = validate(data)
            last_poll = int(time.time())
            if current is None or rev != current["version"]:
                current = publish(data)
                print("Published",rev,flush=True)
            elif read("current.txt").decode() != rev:
                current = publish(data)
            last_s3 = int(time.time())
        except Exception as error:
            failures += 1
            print("Sync error",type(error).__name__,getattr(error,"code",""),getattr(error,"response",{}).get("Error",{}).get("Code",""),flush=True)
        time.sleep(60)


class Handler(BaseHTTPRequestHandler):
    def do_HEAD(self):
        self.do_GET()

    def do_GET(self):
        path = self.path.split("?",1)[0]
        if path == "/metrics":
            metrics = {"last_poll_seconds":last_poll,"last_s3_seconds":last_s3,"failures_total":failures,"ready":int(bool(current))}
            return self.reply("".join(f"zeta_resources_{k} {v}\n" for k,v in metrics.items()).encode(),"text/plain")
        if not current:
            return self.send_error(503)
        if path == "/ready":
            return self.reply(b"ok","text/plain")
        match = re.fullmatch(r"/resources/(?:v/([0-9a-f]{40})/)?(styles/tokens\.css|brand/brand-icon\.svg|manifest\.json)",path)
        if not match:
            return self.send_error(404)
        rev, name = match.groups()
        data = current
        if rev and rev != data["version"]:
            try:
                data = load(rev)
            except ClientError as error:
                return self.send_error(404 if error.response["ResponseMetadata"]["HTTPStatusCode"]==404 else 503)
        if name == "manifest.json":
            body = json.dumps({"version":data["version"],"sha256":data["sha256"]}).encode()
            return self.reply(body,"application/json",rev,data["version"])
        self.reply(data["files"][name].encode(),FILES[name],rev,data["sha256"][name])

    def reply(self, body, mime, immutable=False, etag=None):
        tag = f'"{etag}"'
        cached = etag and self.headers.get("If-None-Match") == tag
        self.send_response(304 if cached else 200)
        self.send_header("Content-Type",mime)
        self.send_header("Cache-Control","public, max-age=31536000, immutable" if immutable else "no-cache")
        if etag:
            self.send_header("ETag",tag)
        self.send_header("Content-Length",str(len(body)))
        self.end_headers()
        if not cached and self.command != "HEAD":
            self.wfile.write(body)


if __name__ == "__main__":
    threading.Thread(target=sync, daemon=True).start()
    ThreadingHTTPServer(("0.0.0.0",8080),Handler).serve_forever()
