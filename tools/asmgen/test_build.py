"""Check actual Make command plans for the two PGO scopes."""
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[2]


class ProfileBuildPlans(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(prefix='qjs-pgo-make-')
        self.root=Path(self.temp.name)
        self.profile=self.root/'training.profdata'
        self.profile.write_bytes(b'command-plan-only')
        self.objects=self.root/'objects'

    def tearDown(self):self.temp.cleanup()

    def plan(self,*flags,targets=('quickjs.o','quickjs-asm-aarch64.o','qjs')):
        return subprocess.run(['make','-n','-B',f'OBJDIR={self.objects}',
                               'CONFIG_CLANG=y','CONFIG_ASM_AARCH64=y',*flags,
                               *[str(self.objects/t) if t.endswith('.o') else t for t in targets]],
                              cwd=ROOT,capture_output=True,text=True)

    def command(self,text,source):
        return next(line for line in text.splitlines() if line.startswith('clang ') and line.endswith(' '+source))

    def test_full_generation_instruments_c_and_handlers_but_not_assembly(self):
        result=self.plan('PGO_GENERATE=y')
        self.assertEqual(result.returncode,0,result.stderr)
        self.assertIn('-fprofile-generate',self.command(result.stdout,'quickjs.c'))
        self.assertNotIn('-fprofile-generate',self.command(result.stdout,'quickjs-asm-aarch64.S'))
        self.assertIn('--profile-generate',result.stdout)

    def test_full_use_has_no_generation_or_profile_runtime_link_flag(self):
        result=self.plan(f'PGO_USE={self.profile}')
        self.assertEqual(result.returncode,0,result.stderr)
        self.assertIn('-fprofile-use='+str(self.profile),self.command(result.stdout,'quickjs.c'))
        self.assertIn('--profile-use '+str(self.profile),result.stdout)
        self.assertNotIn('-fprofile-generate',result.stdout)
        self.assertNotIn('--profile-generate',result.stdout)

    def test_handler_only_does_not_profile_c(self):
        result=self.plan(f'ASM_PGO_USE={self.profile}')
        self.assertEqual(result.returncode,0,result.stderr)
        self.assertNotIn('-fprofile-use',self.command(result.stdout,'quickjs.c'))
        self.assertIn('--profile-use '+str(self.profile),result.stdout)

    def test_compact_call_inlining_requires_the_explicit_make_option(self):
        before=self.plan()
        enabled=self.plan('ASM_INLINE_CALLS=y')
        self.assertEqual(enabled.returncode,0,enabled.stderr)
        self.assertNotIn('--inline-compact-calls',before.stdout)
        self.assertIn('--inline-compact-calls',enabled.stdout)

    def test_conflicting_scopes_fail_instead_of_silently_dropping_flags(self):
        result=self.plan('PGO_GENERATE=y','ASM_PGO_GENERATE=y')
        self.assertNotEqual(result.returncode,0)
        self.assertIn('cannot be combined',result.stderr)

    def test_generation_and_use_are_mutually_exclusive(self):
        result=self.plan('PGO_GENERATE=y',f'PGO_USE={self.profile}')
        self.assertNotEqual(result.returncode,0)
        self.assertIn('mutually exclusive',result.stderr)

    def test_c_only_pgo_does_not_require_the_handler_compiler(self):
        result=subprocess.run(['make','-n','-B',f'OBJDIR={self.objects}',
                               'CONFIG_CLANG=y','PGO_GENERATE=y','LLVM_CLANG=/nonexistent',
                               str(self.objects/'quickjs.o')],cwd=ROOT,capture_output=True,text=True)
        self.assertEqual(result.returncode,0,result.stderr)
        self.assertIn('-fprofile-generate',self.command(result.stdout,'quickjs.c'))
        self.assertNotIn('asmgen/generate.py',result.stdout)
