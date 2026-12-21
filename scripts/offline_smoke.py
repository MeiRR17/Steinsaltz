#!/usr/bin/env python3
"""Run generation with Python network actions denied by an audit hook."""
import pathlib,sys,runpy
ROOT=pathlib.Path(__file__).resolve().parents[1]
def deny_network(event,args):
 if event.startswith('socket.') or event.startswith('urllib.') or event=='http.client.connect':
  raise RuntimeError('offline smoke test: forbidden network action '+event)
sys.addaudithook(deny_network)
sys.path.insert(0,str(ROOT/'scripts'))
sys.argv=[str(ROOT/'scripts/generate.py'),*sys.argv[1:]]
runpy.run_path(str(ROOT/'scripts/generate.py'),run_name='__main__')
