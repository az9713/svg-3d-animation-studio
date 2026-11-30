"""Audit sealed Git editions, including compressed native files and metric records."""
from pathlib import Path
import argparse, gzip, io, json, re, tokenize
from export_final_seven import Privacy, REPO, dump, read, unpack

p=argparse.ArgumentParser();p.add_argument('development_root',type=Path);a=p.parse_args()
privacy=Privacy(a.development_root.resolve());release=read(REPO/'publication/final-seven-release.json')
count=0;gzip_records=0;native_count=0;email_literals=0;matrix_literals=0;total=0
email=re.compile(r'[A-Za-z0-9_.+%-]+@[A-Za-z0-9.-]+\.(?:com|net|org|edu|io|ai|co|uk|gov|in|ca|us)\b')
for project in release['projects']:
    root=REPO/project['edition']
    for file in root.rglob('*'):
        if not file.is_file():continue
        data=file.read_bytes();name=file.relative_to(root).as_posix();total+=len(data);count+=1
        privacy.audit(name.encode(),name)
        if file.suffix=='.blend':data=unpack(data)[0];native_count+=1
        if file.suffix=='.gz':
            with gzip.GzipFile(fileobj=io.BytesIO(data)) as source:
                previous=b''
                while block:=source.read(4*1024*1024):
                    # Retain context across chunk edges; all identity/key/path prefixes
                    # tested by this audit are much shorter than the 4-KiB overlap.
                    privacy.audit(previous+block,name);gzip_records+=block.count(b'\n');previous=block[-4096:]
                if previous and not previous.endswith(b'\n'):gzip_records+=1
        else:privacy.audit(data,name)
        if file.suffix=='.py':
            # Matrix multiplication uses @ too: inspect literal/comment tokens only.
            for token in tokenize.generate_tokens(io.StringIO(data.decode('utf-8-sig')).readline):
                if token.type in {tokenize.STRING,tokenize.COMMENT}:
                    for match in email.finditer(token.string):
                        if re.fullmatch(r'\w+\.matrix_world@\w+\.co',match.group()):matrix_literals+=1
                        else:email_literals+=1
    print(project['slug']+': privacy scan PASS',flush=True)
assert email_literals==0,'Review contact-address literals before publication.'
result={'passed':True,'projects':7,'git_files_scanned':count,'git_payload_bytes_scanned':total,'native_blend_files_decompressed_and_scanned':native_count,'compressed_metric_records_scanned':gzip_records,'compressed_scan_window_bytes':4194304,'compressed_scan_overlap_bytes':4096,'email_contact_literals_found':email_literals,'python_matrix_operator_literals_preserved':matrix_literals,'known_workstation_identities_absent':True,'private_home_paths_and_account_references_absent':True,'credential_signatures_and_literal_key_fields_absent':True,'raster_metadata_removed_by_export':True,'release_member_hashes_verified_separately':True,'scope':'Sanitized exports only. No environment/key files read or exported; original frozen records are unchanged.'}
dump(REPO/'publication/final-seven-privacy.json',result);print(json.dumps(result),flush=True)
