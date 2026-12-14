"""round3 回归：valid_data 校验 env_prefix 类型。"""
from radar_case import RadarCase, data, entry


class ValidDataEnvPrefix(RadarCase):
    def test_non_string_env_prefix_rejected(self):
        for bad in (123, ["X"], {"x": 1}, True):
            self.assertFalse(self.query.valid_data(data(entry(env_prefix=bad))), bad)

    def test_string_or_missing_env_prefix_accepted(self):
        self.assertTrue(self.query.valid_data(data(entry(env_prefix="DEMO"))))
        self.assertTrue(self.query.valid_data(data(entry(env_prefix=None))))
        self.assertTrue(self.query.valid_data(data(entry())))
