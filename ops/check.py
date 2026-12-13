"""Local content and path gate; heuristic, not proof of absence."""
import re, subprocess, sys
patterns=[re.compile(r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----'),re.compile(r'gh[pousr]_[A-Za-z0-9]{30,}'),re.compile(r'AKIA[A-Z0-9]{16}'),re.compile(r'(?i)(?:password|secret|token)\s*[:=]\s*[\"\'][A-Za-z0-9+/=_-]{16,}[\"\']')]
paths=subprocess.check_output(['git','ls-files'],text=True).splitlines()
errors=[]
for name in paths:
    if name=='.env' or name.startswith('secrets/') or name.endswith('.sqlite3'): errors.append(name); continue
    if name=='ops/check.py': continue
    try: data=open(name,encoding='utf8').read()
    except (UnicodeError,OSError): continue
    if any(p.search(data) for p in patterns): errors.append(name)
if errors: print('Gate rechazado: '+', '.join(errors));sys.exit(1)
print(f'Escaneo heurístico: {len(paths)} rutas, sin hallazgos; no garantiza ausencia total')
