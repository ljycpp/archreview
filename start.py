#!/usr/bin/env python3
"""在任意一台电脑上启动本机架构审查页面。

Windows 可双击 start.cmd。macOS 和 Linux 执行 python3 start.py。
"""
import os
import socket
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read_env(path):
    values = {}
    if not path.exists():
        return values
    for line in path.read_text(encoding='utf-8').splitlines():
        text = line.strip()
        if not text or text.startswith('#') or '=' not in text:
            continue
        key, value = text.split('=', 1)
        values[key.strip()] = value.strip().strip('"')
    return values


def port_busy(port):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(0.4)
        return sock.connect_ex(('127.0.0.1', port)) == 0


def has_java(home):
    base = Path(home)
    names = ('java.exe', 'java') if os.name == 'nt' else ('java',)
    return any((base / 'bin' / name).is_file() for name in names)


def home_from_java_command():
    try:
        result = subprocess.run(
            ['java', '-XshowSettings:properties', '-version'],
            capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=20,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    for line in (result.stderr or '').splitlines():
        if 'java.home' not in line or '=' not in line:
            continue
        home = line.split('=', 1)[1].strip()
        if has_java(home):
            return home
    return None


def conda_roots():
    roots = []
    for key in ('CONDA_PREFIX', 'CONDA_EXE'):
        value = os.environ.get(key)
        if not value:
            continue
        path = Path(value)
        if key == 'CONDA_EXE':
            path = path.parent
            if path.name.lower() in ('scripts', 'condabin'):
                path = path.parent
        roots.append(path)
    home = Path.home()
    for name in ('anaconda3', 'anaconda', 'miniconda3', 'miniconda', 'miniforge3'):
        roots.extend((home / name, home / 'AppData' / 'Local' / name, Path('C:/') / name, Path('D:/') / name))
    return roots


def candidate_homes():
    homes = []
    discovered = home_from_java_command()
    if discovered:
        homes.append(discovered)
    for root in conda_roots():
        if not root.is_dir():
            continue
        homes.extend(str(path.parent.parent) for path in root.glob('Library/bin/javac.exe'))
        homes.extend(str(path.parent.parent) for path in root.glob('envs/*/Library/bin/javac.exe'))
        homes.extend(str(path.parent.parent) for path in root.glob('bin/javac'))
    install_roots = [Path(os.environ[key]) for key in ('ProgramFiles', 'ProgramFiles(x86)', 'LOCALAPPDATA') if os.environ.get(key)]
    patterns = (
        'Java/*/bin/javac.exe',
        'Eclipse Adoptium/*/bin/javac.exe',
        'Microsoft/*/bin/javac.exe',
        'Amazon Corretto/*/bin/javac.exe',
        'Zulu/*/bin/javac.exe',
    )
    for root in install_roots:
        if not root.is_dir():
            continue
        for pattern in patterns:
            homes.extend(str(path.parent.parent) for path in root.glob(pattern))
    unique = []
    for home in homes:
        if home not in unique and has_java(home):
            unique.append(home)
    return unique


def java_major(home):
    names = ('java.exe', 'java') if os.name == 'nt' else ('java',)
    binary = next((Path(home) / 'bin' / name for name in names if (Path(home) / 'bin' / name).is_file()), None)
    if binary is None:
        return 0
    try:
        result = subprocess.run([str(binary), '-version'], capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=15)
    except (OSError, subprocess.TimeoutExpired):
        return 0
    match = None
    for line in (result.stderr or result.stdout or '').splitlines():
        if 'version' in line:
            match = line
            break
    if not match:
        return 0
    digits = ''.join(ch if ch.isdigit() or ch == '.' else ' ' for ch in match).split()
    if not digits:
        return 0
    first = digits[0].split('.')
    try:
        major = int(first[0])
        return int(first[1]) if major == 1 and len(first) > 1 else major
    except ValueError:
        return 0


def find_jdk(preferred):
    if preferred and has_java(preferred):
        return str(Path(preferred))
    homes = candidate_homes()
    if not homes:
        return None
    return max(homes, key=java_major)


def run_server():
    """Pass arguments as a list so Windows paths containing spaces stay intact."""
    try:
        return subprocess.run([sys.executable, str(ROOT / 'src' / 'app.py')], cwd=ROOT).returncode
    except KeyboardInterrupt:
        return 0


def main():
    os.chdir(ROOT)
    if sys.version_info < (3, 11):
        print('需要 Python 3.11 或更新的版本。')
        return 1
    env_path = Path(os.getenv('ARCHREVIEW_CONFIG', str(ROOT / '.env')))
    if not env_path.exists():
        example = ROOT / '.env.example'
        if example.exists():
            env_path.write_text(example.read_text(encoding='utf-8'), encoding='utf-8')
            print('已准备配置文件。可在页面的「模型与 API 设置」中填写密钥。')
        else:
            print('缺少 .env.example，无法准备配置文件。')
            return 1
    values = read_env(env_path)
    if not values.get('API_KEY'):
        print('提示：.env 里还没有 API_KEY。页面可以打开，模型审查要在「模型设置」里保存密钥后才会调用。')
    jdk = find_jdk(values.get('JAVA_HOME') or os.getenv('JAVA_HOME', ''))
    if jdk:
        os.environ['JAVA_HOME'] = jdk
        print('使用 JDK：' + jdk)
    else:
        print('提示：没有找到 JDK。请安装 JDK 11 或更新版本，或设置 JAVA_HOME。页面仍会启动，Java 结构扫描暂时不可用。')
    port = int(os.getenv('PORT') or values.get('PORT') or '8088')
    if port_busy(port):
        print(f'http://127.0.0.1:{port} 已经在运行，没有再启动一个。')
        return 0
    print(f'ArchReview http://127.0.0.1:{port}')
    return run_server()


if __name__ == '__main__':
    raise SystemExit(main())
