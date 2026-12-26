from pathlib import Path
import subprocess,json
work=Path(__file__).resolve().parent
exe=work/'check_answers.exe'
subprocess.run(['gcc','-std=c11','-pedantic-errors',str(work/'check_answers.c'),'-o',str(exe)],check=True,capture_output=True,text=True)
actual=subprocess.run([str(exe)],check=True,capture_output=True,text=True,timeout=5).stdout
expected='mixed=SMALL\ncomma=6\nzeros=000\ngate2004=7\ngate2007=18\nswitch=10\nlogical=2,7,12,7\npointer=2,8\nincrement=b\nstruct=10,11,11,1,2,2\n'
assert actual==expected,(actual,expected)
diagnostics={}
for name,code in {
 'for-scope':'#include <stdio.h>\nint main(void){ for(int i=0;i<=3;i++); printf("%d",i); }',
 'extern-conflict':'#include <stdio.h>\nint main(void){ extern int i; printf("%d",i); int i=50; }\nint i=100;',
 'array-member-assignment':'struct B{char author[50];};int main(void){struct B b;b.author="author";}',
}.items():
    path=work/(name+'.c');path.write_text(code,encoding='utf-8')
    result=subprocess.run(['gcc','-std=c11','-pedantic-errors','-fsyntax-only',str(path)],capture_output=True,text=True)
    assert result.returncode!=0,name
    diagnostics[name]=result.stderr
(work/'c-verification.json').write_text(json.dumps({'verified_output':actual,'expected_compile_errors':diagnostics},indent=2),encoding='utf-8')
print(actual)
print('Confirmed compiler diagnostics:',', '.join(diagnostics))
