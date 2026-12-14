#!/usr/bin/env python3
"""Run the host ReXGlue compiler on a local, SDK-generated configuration."""
import argparse
import pathlib
import shutil
import subprocess
import sys
from verify_xex import inspect

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--xex', required=True, type=pathlib.Path)
    parser.add_argument('--config', required=True, type=pathlib.Path)
    parser.add_argument('--rexglue', default='rexglue')
    args = parser.parse_args()
    xex, config = args.xex.resolve(), args.config.resolve()
    try:
        if not inspect(xex)['known_build']:
            raise ValueError('Unsupported executable build')
        if not config.is_file():
            raise ValueError('Generate the configuration with your SDK init command first')
        executable = shutil.which(args.rexglue)
        if not executable:
            raise ValueError('Host ReXGlue executable not installed')
        # Keep compiler artifacts in the local configuration directory.
        log = config.parent / 'codegen.log'
        with log.open('w', encoding='utf-8') as output:
            result = subprocess.run([str(pathlib.Path(executable).resolve()), 'codegen', str(config)],
                                    cwd=config.parent, stdout=output,
                                    stderr=subprocess.STDOUT, check=False)
        print('Codegen exit:', result.returncode, 'Log:', log)
        return result.returncode
    except (ValueError, OSError) as exc:
        print(f'error: {exc}', file=sys.stderr)
        return 2

if __name__ == '__main__':
    sys.exit(main())
