"""Score saved original-side answers with ACPBench's unchanged evaluator."""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from evaluate_gen import GRAMMAR_FILE, get_grammar_task, get_parsed_answer
from evaluators import get_evaluator
from grammar.grammar_parser import ACPGrammarParser


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--inputs', type=Path, required=True)
    parser.add_argument('--answers-dir', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    results = []
    for record in json.loads(args.inputs.read_text()):
        answer = args.answers_dir / record['task_id'] / 'answer.txt'
        reward = 0.0
        if answer.is_file():
            task = f"acp_{record['category']}_gen"
            grammar = ACPGrammarParser(GRAMMAR_FILE, get_grammar_task(task))
            parsed = get_parsed_answer(answer.read_text(), task, grammar)
            if parsed is not None and all(item is not None for item in parsed):
                reward = get_evaluator(record['doc']['group']).get_score([parsed], record['doc'])
        results.append(dict(task_id=record['task_id'], reward=float(reward)))
    if not results:
        raise ValueError('Input cohort is empty')
    output = dict(n_tasks=len(results), mean=sum(r['reward'] for r in results)/len(results), results=results)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(output, indent=2)+'\n')
    print(f"{len(results)} tasks, mean reward {output['mean']:.6f}")


if __name__ == '__main__':
    main()
