import unittest
from package_storage import fix_owner

class TestStorage(unittest.TestCase):
    def test_scope_and_idempotence(self):
        old='d\t755\t501\t20\t/private/var/Keychains'
        new='d\t700\t64\t64\t/private/var/Keychains'
        other='d\t700\t0\t0\t/private/var/keybags\n'
        for suffix in ('','\n'):
            result=fix_owner(other+old+suffix)
            self.assertEqual(result,other+new+suffix)
            self.assertEqual(result,fix_owner(result))
        for bad in ('',old+'\n'+old,old.replace('501','777')):
            with self.assertRaises(ValueError):
                fix_owner(bad)

if __name__=='__main__': unittest.main()
