import argparse
import json
import sys
from pathlib import Path
from .core import audit, compare, report, sensitivity, validate


def main():
    parser = argparse.ArgumentParser(description='Evidence dossiers and conditional remedy analysis')
    parser.add_argument('command', choices=['validate', 'audit', 'report', 'compare', 'sensitivity'])
    parser.add_argument('case', type=Path)
    parser.add_argument('--weights', help='JSON object of criterion weights')
    parser.add_argument('--scenarios', type=Path, help='JSON file mapping scenario names to criterion weights')
    args = parser.parse_args()
    if args.command == 'sensitivity' and args.scenarios is None:
        parser.error('sensitivity requires --scenarios')
    try:
        case = json.loads(args.case.read_text(encoding='utf-8'))
        if args.command == 'report':
            print(report(case))
            return 0
        if args.command == 'validate':
            result = {'valid': True, 'case_id': validate(case)['id']}
        elif args.command == 'audit':
            result = audit(case)
        elif args.command == 'compare':
            result = compare(case, json.loads(args.weights or '{}'))
        else:
            scenarios = json.loads(args.scenarios.read_text(encoding='utf-8'))
            result = sensitivity(case, scenarios)
        print(json.dumps(result, indent=2, ensure_ascii=False))
    except (OSError, ValueError, TypeError, KeyError) as error:
        print(f'Error: {error}', file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    sys.exit(main())
