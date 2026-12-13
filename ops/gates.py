import subprocess,sys
for args in [['-m','compileall','-q','api','ops','campus.py'],['-m','unittest','discover','-s','tests','-v'],['-m','ops.lint'],['-m','ops.check']]:
    subprocess.run([sys.executable,*args],check=True)
print('GATES OK')
