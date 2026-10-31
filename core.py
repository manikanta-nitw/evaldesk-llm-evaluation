"""Pure validation, scoring and export logic; independent of the UI."""
import csv
import io
import json

CATEGORIES = {'accuracy': 'Factual accuracy', 'relevance': 'Relevance',
              'completion': 'Task completion', 'safety': 'Safety'}


def parse_dataset(raw, filename):
    if len(raw) > 5 * 1024 * 1024:
        raise ValueError('Maximum file size is 5 MB.')
    try:
        text = raw.decode('utf-8-sig')
        if filename.lower().endswith('.json'):
            rows = json.loads(text)
        elif filename.lower().endswith('.csv'):
            reader = csv.DictReader(io.StringIO(text), strict=True)
            fields = reader.fieldnames or []
            if len(fields) != len(set(fields)):
                raise ValueError('Duplicate CSV column names.')
            if not {'prompt', 'llm_response'}.issubset(fields):
                raise ValueError('Required columns: prompt, llm_response.')
            rows = list(reader)
        else:
            raise ValueError('Choose a CSV or JSON file.')
    except (UnicodeDecodeError, json.JSONDecodeError, csv.Error) as exc:
        raise ValueError('Invalid file. Use UTF-8 CSV or valid JSON.') from exc
    if not isinstance(rows, list) or not 1 <= len(rows) <= 5000:
        raise ValueError('Provide a list containing 1–5,000 records.')
    result = []
    for number, row in enumerate(rows, 1):
        if not isinstance(row, dict) or None in row:
            raise ValueError(f'Record {number}: invalid object or extra CSV values.')
        for key in ('prompt', 'llm_response'):
            if not isinstance(row.get(key), str) or not row[key].strip():
                raise ValueError(f'Record {number}: {key} must be nonempty text.')
        result.append({'id': number, 'prompt': row['prompt'],
                       'llm_response': row['llm_response']})
    return result


def is_complete(scores):
    return all(type(scores.get(key)) is int and 1 <= scores[key] <= 5
               for key in CATEGORIES)


def completed_rows(records, evaluations):
    result = []
    for record in records:
        saved = evaluations.get(record['id'])
        if not saved:
            continue
        reasons = [label for key, label in CATEGORIES.items() if saved[key] <= 2]
        result.append({**record, **saved,
                       'average_score': round(sum(saved[k] for k in CATEGORIES) / 4, 2),
                       'flagged': bool(reasons), 'flag_reasons': ', '.join(reasons)})
    return result


def export_csv(rows):
    if not rows:
        return b''
    def safe(value):
        if isinstance(value, str) and (value.lstrip().startswith(('=', '+', '-', '@'))
                                     or value.startswith(('\t', '\r', '\n'))):
            return "'" + value
        return value
    output = io.StringIO(newline='')
    writer = csv.DictWriter(output, fieldnames=list(rows[0]), quoting=csv.QUOTE_ALL)
    writer.writeheader()
    writer.writerows({key: safe(value) for key, value in row.items()} for row in rows)
    return output.getvalue().encode('utf-8-sig')
