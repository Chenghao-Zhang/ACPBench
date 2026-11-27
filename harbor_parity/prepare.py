"""Prepare the original ACPBench-Hard two-shot test inputs without importing an adapter."""
import argparse
import gzip
import json
from pathlib import Path

import yaml
from jinja2 import Template


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir', type=Path, required=True)
    parser.add_argument('--split', choices=['full', 'parity'], default='parity')
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    args.output_dir.mkdir(parents=True, exist_ok=True)
    records = []
    for category, config_name in [('app', 'app'), ('areach', 'act_reach'), ('just', 'just'),
                                  ('land', 'land'), ('nexta', 'next_act'), ('prog', 'prog'),
                                  ('reach', 'reach'), ('val', 'val')]:
        config = yaml.safe_load((root / f'configs/tasks/acp_gen_chat/{config_name}.yaml').read_text())
        template = Template(config['doc_to_text'])
        fewshot = '\n\n'.join(template.render(**sample) + ' ' + sample['answer']
                              for sample in config['fewshot_config']['samples'][:2])
        with gzip.open(root / f'dataset/{category}/test.gen.json.gz', 'rt') as stream:
            examples = json.load(stream)
        for index, example in enumerate(examples):
            if args.split == 'parity' and index % 10:
                continue
            task_id = f"acpbench-hard-{category}-{str(example['id']).replace('-', 'n')}"
            prompt = 'Save your answer to /app/answer.txt.\n\n'
            prompt += fewshot + '\n\n' + template.render(**example) + '\n'
            records.append(dict(task_id=task_id, category=category, prompt=prompt, doc=example))
    (args.output_dir / 'inputs.json').write_text(json.dumps(records, indent=2)+'\n')
    print(f'Prepared {len(records)} original-side records')


if __name__ == '__main__':
    main()
