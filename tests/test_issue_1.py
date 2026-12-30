import re
import sys
from pathlib import Path

from click.testing import CliRunner

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from hktkzyx_toolbox.scripts.electronics import hktkzyx_electronics  # noqa: E402
from hktkzyx_toolbox.scripts.finance import hktkzyx_finance  # noqa: E402


def _invoke(group, *args):
    result = CliRunner().invoke(group, list(args), terminal_width=120)
    assert result.exit_code == 0, result.output
    return result.output


def _option_help(output, option):
    # Click may put the description below a long list of choices.
    entries = re.split(r'\n +(?=-)', output)
    entry, = [entry for entry in entries if option in entry.split()]
    return ' '.join(entry.split())


def test_current_help_uses_milliamps():
    output = _invoke(hktkzyx_electronics, 'led-divider-resistance', '--help')
    current = _option_help(output, '--current')
    assert '电流(mA)' in current
    assert '电流(V)' not in current


def test_work_current_range_description():
    output = _invoke(hktkzyx_electronics, 'led-work-current-range', '--help')
    assert 'LED 工作电流范围' in output
    assert 'LED 分压电阻范围' not in output
    group = _invoke(hktkzyx_electronics, '--help')
    assert 'led-work-current-range LED 工作电流范围' in ' '.join(group.split())


def test_electronics_defaults():
    for command in ('led-divider-resistance', 'led-divider-resistance-range',
                    'led-work-current', 'led-work-current-range'):
        output = _invoke(hktkzyx_electronics, command, '--help')
        assert '[default: o]' in _option_help(output, '--kind'), command

    output = _invoke(hktkzyx_electronics, 'standard-resistance', '--help')
    assert '[default: E24]' in _option_help(output, '--series')
    assert '[default: nearest]' in _option_help(output, '--mode')


def test_personal_pension_default():
    output = _invoke(hktkzyx_finance, 'social-personal-pension', '--help')
    # Click can include the integer range in the same brackets as the default.
    assert re.search(r'\[default: 60(?:;|\])', _option_help(output, '--retire-age'))


def test_divider_resistance_with_default_kind():
    output = _invoke(hktkzyx_electronics, 'led-divider-resistance',
                     '--voltage', '5', '--current', '4.772')
    # The default LED has a measured forward voltage of 2.880 V at 4.772 mA.
    expected_ohms = (5 - 2.880) / (4.772 / 1000)
    assert output == f'{expected_ohms:.0f} Ω\n'
