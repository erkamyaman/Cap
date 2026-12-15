import hashlib,json,pathlib,sys
base,case=sys.argv[1:]
files=sorted((pathlib.Path(__file__).parent/base/case).glob('*.png'))
assert len(files)==4
print(json.dumps([hashlib.sha256(i.read_bytes()).hexdigest() for i in files]))
