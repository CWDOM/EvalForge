import argparse
from pathlib import Path
from .engine import evaluate
from .report import write_report

def main():
    parser=argparse.ArgumentParser(description='Evaluate trusted reference and deliberately incorrect implementations.')
    parser.add_argument('--out',type=Path,default=Path('output'))
    args=parser.parse_args()
    result=evaluate()
    write_report(args.out,'EvalForge | Deterministic code evaluation',**result)
    print(result['summary'])
    print(f'Report: {args.out / "index.html"}')
    summary=result['summary']
    return int(summary['references_passing']!=summary['tasks'] or summary['mutants_rejected']!=summary['mutants_total'])

if __name__=='__main__':
    raise SystemExit(main())
