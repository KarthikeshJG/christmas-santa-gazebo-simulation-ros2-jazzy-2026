"""Run with python3 tests/graphics.py. No ROS, display or GPU required."""
import os
from pathlib import Path
import runpy
import subprocess as sp
import unittest
from unittest.mock import Mock, patch

fly = runpy.run_path(str(Path(__file__).resolve().parents[1]/'scripts'/'fly'))
select = fly['select_graphics']


def result(name, accelerated='yes'):
    return sp.CompletedProcess([], 0, f'Accelerated: {accelerated}\nOpenGL renderer string: {name}\n', '')


gpu = result('D3D12 (NVIDIA GeForce RTX 3060 Laptop GPU)')
cpu = result('llvmpipe (LLVM)', 'no')


@patch.dict(os.environ, {'DISPLAY': ':0'}, clear=True)
@patch('subprocess.run')
class GraphicsTests(unittest.TestCase):
    def test_strict_nvidia(self, run):
        run.return_value = gpu
        mode, env = select('nvidia', True)
        self.assertEqual(mode, 'nvidia')
        self.assertEqual(env['MESA_D3D12_DEFAULT_ADAPTER_NAME'], 'NVIDIA')
        self.assertEqual(env['GALLIUM_DRIVER'], 'd3d12')
        self.assertNotIn('GALLIUM_DRIVER', os.environ)

    def test_wrong_gpu_fails_strict_check(self, run):
        run.return_value = result('D3D12 (AMD Radeon)')
        with self.assertRaisesRegex(RuntimeError, 'Expected NVIDIA'):
            select('nvidia', True)

    def test_bad_probe_falls_back_once(self, run):
        for failure in [sp.CompletedProcess([], -11, '', ''), sp.TimeoutExpired('glxinfo', 10), cpu]:
            run.reset_mock()
            run.side_effect = [failure, cpu]
            mode, env = select('auto', True)
            self.assertEqual(run.call_count, 2)
            self.assertEqual(mode, 'software')
            self.assertEqual(env['GALLIUM_DRIVER'], 'llvmpipe')
            self.assertEqual(env['LIBGL_ALWAYS_SOFTWARE'], '1')

    def test_software_override(self, run):
        os.environ.update(LIBGL_ALWAYS_SOFTWARE='1', GALLIUM_DRIVER='d3d12')
        run.return_value = cpu
        self.assertEqual(select('auto', True)[1]['GALLIUM_DRIVER'], 'llvmpipe')
        run.assert_called_once()

    def test_native_linux(self, run):
        run.return_value = result('NVIDIA GeForce RTX')
        self.assertNotIn('GALLIUM_DRIVER', select('auto', False)[1])

    def test_no_display(self, run):
        del os.environ['DISPLAY']
        with self.assertRaisesRegex(RuntimeError, 'DISPLAY'):
            select('auto', True)
        run.assert_not_called()

    @patch('subprocess.Popen')
    def test_gui_retry_keeps_server_and_bridge(self, launch, run):
        run.return_value = cpu
        server, bridge, crashed, closed = [Mock() for _ in range(4)]
        crashed.poll.return_value = crashed.returncode = -11
        closed.poll.return_value = closed.returncode = 0
        launch.side_effect = [server, bridge, crashed, closed]
        with patch.object(Path, 'home', return_value=Path('/test-home')):
            status = fly['run'](Path('/share'), 'test.config', 'ogre', 'auto', {}, True)
        self.assertEqual(status, 0)
        calls = launch.call_args_list
        self.assertEqual(len(calls), 4)
        self.assertEqual(calls[2].args, calls[3].args)
        self.assertEqual(calls[3].args[0][:3], ('gz', 'sim', '-g'))
        self.assertEqual(calls[3].kwargs['env']['LIBGL_ALWAYS_SOFTWARE'], '1')


if __name__ == '__main__':
    unittest.main()
