from pathlib import Path
import ast, sys
errors=[]; n=0
for path in sorted(Path('.').rglob('*.py')):
    if any(part.startswith('.') or part in ('runtime','__pycache__') for part in path.parts): continue
    text=path.read_text(encoding='utf8');ast.parse(text);n+=1
    for i,line in enumerate(text.splitlines(),1):
        if line.rstrip()!=line or '\t' in line: errors.append(f'{path}:{i}')
if errors: print('Lint básico: '+', '.join(errors));sys.exit(1)
print(f'Lint básico: {n} archivos; AST, tabulación y espacios finales OK')
