"""Run manually: python scripts/create_admin.py. Never ships default credentials."""
import getpass
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from lms import storage

def main():
    storage.init()
    print('Create a Synapse LMS administrator (no default account is supplied).')
    username=input('Admin username: ').strip()
    display=input('Display name: ').strip()
    pwd=getpass.getpass('Password (at least 12 characters): ')
    repeat=getpass.getpass('Confirm password: ')
    if pwd!=repeat:raise SystemExit('Passwords did not match.')
    uid=storage.create_user(username,display,pwd,'admin')
    print(f'Administrator created (internal id {uid}).')
if __name__=='__main__':main()
