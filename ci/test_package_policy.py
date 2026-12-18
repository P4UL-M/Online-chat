import importlib.util
from pathlib import Path
import unittest
spec = importlib.util.spec_from_file_location('package_policy', Path(__file__).with_name('package-visibility.py'))
policy = importlib.util.module_from_spec(spec)
spec.loader.exec_module(policy)


class VisibilityPolicy(unittest.TestCase):
    def test_public_source_can_publish_public_image(self):
        result = policy.check_policy({'full_name': policy.REPOSITORY, 'private': False},
                                     {'visibility': 'public'}, 200)
        self.assertEqual('public', result['package_visibility'])
        self.assertFalse(result['source_repository_private'])

    def test_private_source_cannot_publish_public_image(self):
        with self.assertRaises(ValueError):
            policy.check_policy({'full_name': policy.REPOSITORY, 'private': True},
                                {'visibility': 'public'}, 200)

    def test_private_source_private_registry_is_allowed(self):
        result = policy.check_policy({'full_name': policy.REPOSITORY, 'private': True},
                                     {'visibility': 'private'}, 403)
        self.assertEqual('private', result['package_visibility'])

    def test_claimed_private_but_anonymous_is_refused(self):
        with self.assertRaises(ValueError):
            policy.check_policy({'full_name': policy.REPOSITORY, 'private': False},
                                {'visibility': 'private'}, 200)

    def test_unknown_source_visibility_is_refused(self):
        with self.assertRaises(ValueError):
            policy.check_policy({'full_name': policy.REPOSITORY}, {'visibility': 'public'}, 200)
