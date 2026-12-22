import argparse
import json
import sys
from pathlib import Path
from .core import InvalidCase, audit, compare, report, validate


def main():
    parser = argparse.ArgumentParser(description='Evidence dossiers and conditional remedy analysis')
    parser.add_argument('command', choices=['validate', 'audit', 'report', 'compare'])
    parser.add_argument('case', type=Path)
    parser.add_argument('--weights', help='JSON object of criterion weights')
    args = parser.parse_args()
    try:
        case = json.loads(args.case.read_text(encoding='utf-8'))
        if args.command == 'report':
            print(report(case))
        else:
            result = {'valid': True, 'case_id': validate(case)['id']} if args.command == 'validate' else audit(case) if args.command == 'audit' else compare(case, json.loads(args.weights or '{}'))
            print(json.dumps(result, indent=2, ensure_ascii=False))
    except (OSError, ValueError, TypeError, KeyError) as error:
        print(f'Error: {error}', file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    sys.exit(main())
