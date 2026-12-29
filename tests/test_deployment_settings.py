import os
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from app import deployment_settings
from app.core import Invalid


class SettingsTests(unittest.IsolatedAsyncioTestCase):
    async def test_explicit_owner_only_and_other_deployment_denied(self):
        async def get(path):
            self.assertEqual(path, "deployment-settings/vps-https.json")
            return {
                "deployment": "vps-https",
                "tenant": "acme-manufacturing",
                "members": {"VPS owner": "owner"},
            }

        with patch.dict(
            os.environ,
            {"STUDIO_PUBLIC_HOST": "studio.example.com", "STUDIO_DEPLOYMENT_ID": "vps-https"},
        ):
            await deployment_settings.load(SimpleNamespace(get=get, ident=lambda s: s))
            self.assertEqual(os.environ["STUDIO_RECORD_ADMINS"], "VPS owner")
            self.assertNotIn("ssh-owner", os.environ["STUDIO_TENANT_MEMBERS"])

        async def wrong(path):
            return {"deployment": "other"}

        with patch.dict(
            os.environ,
            {"STUDIO_PUBLIC_HOST": "studio.example.com", "STUDIO_DEPLOYMENT_ID": "vps-https"},
        ):
            with self.assertRaises(Invalid):
                await deployment_settings.load(SimpleNamespace(get=wrong, ident=lambda s: s))
