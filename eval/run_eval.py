
import json
import sys
import time

from agent.agent import answer
from agent.executor import run_query
from eval.questions import QUESTIONS
print("Number of questions:", len(QUESTIONS))
print("First question:", QUESTIONS[0])
print("Gold SQL of first question:", QUESTIONS[0]['gold_sql'])

DB = 'data/chinook.db'


def same(a, b):
    # Compare rows ignoring order and column names
    return sorted(map(repr, a)) == sorted(map(repr, b))


def run(mode):
    if mode == 'repair':
        from agent.agent import answer_with_repair as fn
    else:
        fn = answer

    results, correct = [], 0

    for q in QUESTIONS:
        gold = run_query(DB, q['gold_sql'], max_rows=10000)
        out = fn(q['question'], DB, max_rows=10000)

        ok = bool(
            out.get('ok')
            and gold['ok']
            and same(out['rows'], gold['rows'])
        )

        correct += ok

        results.append({
            'level': q['level'],
            'question': q['question'],
            'predicted_sql': out['sql'],
            'correct': ok,
            'error': out.get('error')
        })

        time.sleep(5)
      # Avoid hitting API rate limits
    print("\nFAILED QUESTIONS:")
    for r in results:
        if not r['correct']:
            print("\nQUESTION:", r['question'])
            print("PREDICTED SQL:", r['predicted_sql'])
            print("ERROR:", r['error'])

    print(
        f'{mode}: {correct}/{len(QUESTIONS)} '
        f'= {correct / len(QUESTIONS):.0%}'
    )

    with open(f'eval/results_{mode}.json', 'w') as f:
        json.dump(results, f, indent=2)


if __name__ == '__main__':
    run(sys.argv[1])
