"""Recreate pristine practice files and check the exercise using a reference calculation.

Run from the repository root. Refuses to overwrite an existing assessment.
Contains author checks: finish the assessment before reading further.
"""
import ast
from pathlib import Path
import json
import random

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
assert not (ROOT / 'assessment.ipynb').exists(), 'Refusing to overwrite your practice.'
(ROOT / 'data').mkdir(exist_ok=True)
rng = random.Random(20261128)

customers = pd.DataFrame([
    {'customer_id': f'C{i:03}',
     'city': [' Bangkok ', 'CHIANG MAI', 'phuket', None][(i - 1) % 4],
     'segment': ['new', 'returning', 'returning'][i % 3]}
    for i in range(1, 49)
])
records = []
for i in range(240):
    category = rng.choice(['electronics', 'home', 'clothing'])
    records.append({
        'order_id': f'O{i+1:04}',
        'customer_id': f'C{rng.randint(1, 48):03}',
        'order_date': (pd.Timestamp('2026-10-01') + pd.Timedelta(days=rng.randrange(61))).strftime('%Y-%m-%d'),
        'category': category,
        'status': rng.choice(['completed', 'completed', 'completed', 'cancelled', 'returned']),
        'quantity': str(rng.randint(1, 5)),
        'unit_price': str(rng.choice([250, 500, 1000, 2000, 4000])),
        'discount_pct': rng.choice(['0', '0.1', '0.2', '']),
    })
# Deliberate defects have separate rows so the rules are easy to audit.
for idx, field, value in [
    (0, 'quantity', 'bad'), (1, 'quantity', '0'),
    (2, 'unit_price', 'unknown'), (3, 'unit_price', '-100'),
    (4, 'order_date', 'not-a-date'), (5, 'order_date', '2026-11-31'),
    (6, 'discount_pct', '1.2'), (7, 'discount_pct', '-0.1'),
    (8, 'customer_id', 'C999'), (9, 'customer_id', 'C999'),
]:
    records[idx][field] = value
records[8]['status'] = records[9]['status'] = 'completed'
for i, row in enumerate(records):
    if i % 7 == 0:
        row['status'] = ' ' + row['status'].upper() + ' '
    if i % 11 == 0:
        row['category'] = ' ' + row['category'].upper() + ' '
orders = pd.DataFrame(records + [dict(records[i]) for i in [20, 40, 60, 80, 100, 120]])
orders = orders.sample(frac=1, random_state=17).reset_index(drop=True)
orders.to_csv(ROOT / 'data/orders.csv', index=False)
customers.to_csv(ROOT / 'data/customers.csv', index=False)

cells = []
def cell(kind, text):
    item = {'cell_type': kind, 'id': f'pandas06-{len(cells):02}', 'metadata': {},
            'source': text.splitlines(keepends=True)}
    if kind == 'code':
        item.update(execution_count=None, outputs=[])
    cells.append(item)

def exercise(title, instructions, starter):
    cell('markdown', title + '\n\n' + instructions)
    cell('code', starter)

cell('markdown', '''# Mock assessment 06: Pandas essentials

A retailer wants to understand its completed sales and identify its best customers. Clean two small datasets and produce a reliable report.

**Suggested time:** 60-75 minutes. **Score:** 100 points across eight tasks. Work in order. Explain your reasoning briefly before each solution. Try without hints first; there is no need for SQL or machine learning.

All data is synthetic. The notebook contains unfinished exercises, optional hints, and structural self-checks. It does not include a worked solution. Keep raw tables unchanged. Prefer Pandas column operations over row-by-row loops.''')
cell('markdown', '''## Data dictionary and business rules

`orders.csv`: one row per order **after cleaning duplicates**. An order contains one product category. Repeated order IDs in the raw file are exact duplicate records.

| Column | Meaning |
| --- | --- |
| `order_id` | Order identifier |
| `customer_id` | Customer identifier; some IDs have no customer-table match |
| `order_date` | Date as text, intended format YYYY-MM-DD |
| `category` | electronics, home, or clothing, with inconsistent case/spacing |
| `status` | completed, cancelled, or returned, with inconsistent case/spacing |
| `quantity` | Number of units; may contain invalid data |
| `unit_price` | Price per unit in THB; may contain invalid data |
| `discount_pct` | Fractional discount: 0.1 means 10%; blank means no discount |

`customers.csv`: one row per customer. `customer_id` is unique. `city` has inconsistent case/spacing and some missing values. `segment` is new or returning.

Apply these rules consistently:

1. Remove exact duplicate orders. Normalize status and category to lowercase without surrounding spaces.
2. Parse numeric columns and dates; invalid values become missing. Fill blank discounts with zero **before validating discounts**.
3. Exclude orders with missing/invalid dates, nonnumeric or nonpositive quantity/price, or discounts outside [0, 1]. Keep every status at this cleaning stage.
4. Only completed orders contribute to the sales report. Ignore cancelled and returned orders entirely; do not subtract them.
5. Revenue = quantity × unit_price × (1 − discount_pct). Each order has one revenue value.
6. Normalize customer cities to title case without surrounding spaces. Fill missing cities with `Unknown`. After joining, use `Unknown` for unmatched cities and segments too. Retain unmatched orders in all revenue totals and report them separately.
7. Use calendar months and round reported monetary amounts to two decimals. For ranking ties, use ascending customer_id. Dates in range filters include both endpoints.

For this exercise, decimals are sufficient for currency calculations. Monetary self-checks should allow for floating-point rounding.''')
cell('code', '''from pathlib import Path
import pandas as pd

data_dir = Path('data')
if not (data_dir / 'orders.csv').exists():
    data_dir = Path('mock_assessment_06/data')

orders_raw = pd.read_csv(data_dir / 'orders.csv')
customers_raw = pd.read_csv(data_dir / 'customers.csv')
orders_raw.head()
''')
exercise('## 1. Inspect before changing anything — 10 points',
'''Inspect both tables. Report row/column counts, data types, missing counts, exact duplicate orders, duplicate customer IDs, and raw status/category values. Distinguish raw missing values from invalid values that will become missing after conversion.

Explain: What does one row represent in each table? Why is a missing discount treated differently from a missing price?''',
'# TODO: inspect orders_raw and customers_raw.\n')
exercise('## 2. Clean and validate — 20 points',
'''Create `orders_clean` and `customers_clean` using the rules above. Work on copies. Record how many exact duplicates you removed and how many additional orders failed validation. Do not drop customers with missing cities.

Explain: Why can calling `.dropna()` on the entire raw table discard legitimate orders?''',
'# TODO: copy, deduplicate, normalize, convert, and validate.\n# Keep orders_raw and customers_raw unchanged.\n')
exercise('## 3. Calculate columns without a loop — 10 points',
'''Create `sales` containing only completed orders from `orders_clean`. Add `gross_revenue` (quantity × unit_price), `revenue` after discount, and `month` as a YYYY-MM string derived from the parsed order date. Use column operations.

Explain: Why does iterating over a column visit repeated values? Why is a loop unnecessary for calculating revenue?''',
'# TODO: create sales and the three derived columns.\n')
exercise('## 4. Combine filters — 10 points',
'''Create `november_electronics` containing completed electronics orders dated November 1-30, 2026, with revenue **at least 3,000 THB**. Include only `order_id`, `customer_id`, `order_date`, and `revenue`. Sort by revenue descending, then order_id ascending. Report its order count and total revenue.

Explain: What changes if you combine the category and revenue conditions with `|` instead of `&`? Is `.loc` required to filter rows?''',
'# TODO: combine conditions built from sales; select and sort the result.\n')
exercise('## 5. Join without losing or multiplying orders — 15 points',
'''Create `sales_enriched` by joining `sales` to `customers_clean` on customer_id. Keep every sales row. Validate the relationship as many orders to one customer and retain a merge indicator named `_merge`. Apply the Unknown-label rule.

Create `unmatched_orders`, containing orders with no customer-table match. Confirm that both row count and total revenue are unchanged by the join.

Explain: Why would an inner join change the report? What could happen if the customer table contained duplicate customer IDs?''',
'# TODO: merge with validation, inspect unmatched IDs, and fill labels.\n')
exercise('## 6. Group and aggregate — 15 points',
'''Create `city_summary`, one row per city, with these columns:

- `city`
- `order_count`: number of completed orders
- `customer_count`: number of distinct customer IDs
- `total_revenue`: sum of revenue
- `average_order_value`: mean order revenue

Include Unknown city. Sort by total_revenue descending, then city ascending. Confirm that city revenue totals reconcile to all sales. Count distinct IDs even if an ID has no customer-table match.

Explain: Why are order_count and customer_count different?''',
'# TODO: aggregate sales_enriched by city.\n')
exercise('## 7. Reshape a monthly report — 10 points',
'''Create `monthly_category_revenue` with months as rows, categories as columns, and summed revenue as values. Include all three categories in alphabetical order, October before November, and fill absent combinations with zero. Do not add totals as an extra row or column.

Confirm that the table total equals all completed-sales revenue. Explain why a pivot that sums values can handle repeated month/category combinations.''',
'# TODO: build the month-by-category revenue table.\n')
exercise('## 8. Rank customers and retain row detail — 10 points',
'''First create `customer_totals`: one row per customer_id and city, with `customer_revenue` and `order_count`. Include unmatched customer IDs under Unknown city.

Then create `top_customers`: the top two customers **within each city** by customer_revenue, using ascending customer_id for ties. A city with only one customer keeps one row.

Finally create `sales_with_customer_total`, keeping every row from `sales_enriched` and adding `customer_total_revenue`: that customer's total across all completed orders. Use a group operation that returns one value per original row. Each customer has a single city in this dataset.

Explain: How does aggregation differ from a group transformation? Why is selecting the first two order rows per city different from selecting the top two customers?''',
'# TODO: customer aggregation, ranking per city, and a row-preserving group transformation.\n')
cell('markdown', '''## Business recommendation

In three sentences: identify the highest-revenue city, name its leading customer, and state one data-quality issue affecting interpretation. Base this on your outputs. Include the Unknown group in the rankings if its revenue qualifies.

Your recommendation:

...''')
cell('markdown', '''## Optional self-checks

Run this cell after completing all eight tasks. These checks cover output structure and reconciliation, not every calculation. A passing check does not replace checking your filters and explaining the business rules.''')
cell('code', '''# Uncomment the checks when your outputs are ready.
# assert orders_clean['order_id'].is_unique
# assert customers_clean['customer_id'].is_unique
# assert orders_clean['order_date'].notna().all()
# assert orders_clean[['quantity', 'unit_price']].gt(0).all().all()
# assert orders_clean['discount_pct'].between(0, 1).all()
# assert sales['status'].eq('completed').all()
# assert len(sales_enriched) == len(sales)
# assert abs(sales_enriched['revenue'].sum() - sales['revenue'].sum()) < 0.01
# assert abs(city_summary['total_revenue'].sum() - sales['revenue'].sum()) < 0.01
# assert list(monthly_category_revenue.index) == ['2026-10', '2026-11']
# assert list(monthly_category_revenue.columns) == ['clothing', 'electronics', 'home']
# assert abs(monthly_category_revenue.to_numpy().sum() - sales['revenue'].sum()) < 0.01
# assert not top_customers.duplicated(['city', 'customer_id']).any()
# assert top_customers.groupby('city').size().le(2).all()
# assert len(sales_with_customer_total) == len(sales_enriched)
''')
cell('markdown', '''## Hints — try first, then expand

<details><summary>Cleaning and conversion</summary>

Useful tools: `.copy()`, `.drop_duplicates()`, `.str.strip()`, `.str.lower()`, `.str.title()`, `pd.to_numeric(..., errors='coerce')`, `pd.to_datetime(..., format='%Y-%m-%d', errors='coerce')`, `.fillna()`, `.notna()`, and `.between()`.

</details>

<details><summary>Filtering and dates</summary>

Build every Boolean condition from the same DataFrame you are filtering. Wrap comparisons in parentheses when combining with `&` or `|`. `.loc[mask, columns]` selects rows and columns together. `.dt.strftime('%Y-%m')` produces month labels.

</details>

<details><summary>Joins and missing groups</summary>

A left merge keeps every left-table row. `validate='many_to_one'` checks that right-hand keys are unique; `indicator=True` records matches. Fill group labels before grouping: groupby normally excludes missing keys.

</details>

<details><summary>Summaries and reshaping</summary>

Use `.groupby(...).agg(...)` with named aggregations. `size` counts rows, `nunique` counts distinct values, and `mean` averages order values. `.pivot_table(..., aggfunc='sum', fill_value=0)` combines repeated keys; `.reindex()` can enforce row and column order.

</details>

<details><summary>Ranking and preserving original rows</summary>

Aggregate customers before ranking them. Sort by city, revenue descending, and ID ascending, then select the first two rows within each city. `.groupby(...)[...].transform('sum')` repeats a group total alongside each original row.

</details>

## Optional stretch

Repeat task 4 for every category without copying the filtering code three times. Then report month-over-month revenue growth by category. Define what to do if the previous month's revenue is zero.

## Self-marking

For each task, award roughly half its points for correct output and half for following the rules, verifying the result, and explaining the reasoning. Record the time taken and any hints used. The `_authoring` folder is for generating and validating the exercise; leave it closed during practice.''')

notebook = {'cells': cells, 'metadata': {
    'kernelspec': {'display_name': 'Python 3', 'language': 'python', 'name': 'python3'},
    'language_info': {'name': 'python', 'version': '3.11'}},
    'nbformat': 4, 'nbformat_minor': 5}

# Reference checks exercise each required operation without adding answers to the notebook.
raw = pd.read_csv(ROOT / 'data/orders.csv')
clean = raw.drop_duplicates().copy()
assert len(raw) - len(clean) == 6
for col in ['status', 'category']:
    clean[col] = clean[col].str.strip().str.lower()
for col in ['quantity', 'unit_price', 'discount_pct']:
    clean[col] = pd.to_numeric(clean[col], errors='coerce')
clean['discount_pct'] = clean['discount_pct'].fillna(0)
clean['order_date'] = pd.to_datetime(clean['order_date'], format='%Y-%m-%d', errors='coerce')
valid = (clean['order_date'].notna() & clean['quantity'].gt(0)
         & clean['unit_price'].gt(0) & clean['discount_pct'].between(0, 1))
assert (~valid).sum() == 8
clean = clean.loc[valid].copy()
assert clean['order_id'].is_unique and len(clean) == 232
sales = clean.loc[clean['status'].eq('completed')].copy()
sales['gross_revenue'] = sales['quantity'] * sales['unit_price']
sales['revenue'] = sales['gross_revenue'] * (1 - sales['discount_pct'])
sales['month'] = sales['order_date'].dt.strftime('%Y-%m')
filtered = sales.loc[sales['category'].eq('electronics') & sales['order_date'].between('2026-11-01', '2026-11-30') & sales['revenue'].ge(3000)]
assert len(filtered) > 0
customers['city'] = customers['city'].str.strip().str.title().fillna('Unknown')
enriched = sales.merge(customers, on='customer_id', how='left', validate='many_to_one', indicator=True)
enriched[['city', 'segment']] = enriched[['city', 'segment']].fillna('Unknown')
assert enriched['_merge'].eq('left_only').sum() == 2
assert len(enriched) == len(sales)
summary = enriched.groupby('city').agg(order_count=('order_id', 'size'), customer_count=('customer_id', 'nunique'), total_revenue=('revenue', 'sum'), average_order_value=('revenue', 'mean'))
pivot = enriched.pivot_table(index='month', columns='category', values='revenue', aggfunc='sum', fill_value=0).reindex(index=['2026-10', '2026-11'], columns=['clothing', 'electronics', 'home'], fill_value=0)
assert abs(summary['total_revenue'].sum() - sales['revenue'].sum()) < 0.01
assert abs(pivot.to_numpy().sum() - sales['revenue'].sum()) < 0.01
totals = enriched.groupby(['customer_id', 'city'], as_index=False).agg(customer_revenue=('revenue', 'sum'), order_count=('order_id', 'size'))
top = totals.sort_values(['city', 'customer_revenue', 'customer_id'], ascending=[True, False, True]).groupby('city').head(2)
assert len(top) == 8 and not top.duplicated(['customer_id', 'city']).any()
transformed = enriched.groupby('customer_id')['revenue'].transform('sum')
assert len(transformed) == len(sales)
assert abs(transformed.groupby(enriched['customer_id']).first().sum() - sales['revenue'].sum()) < 0.01
assert (sales['revenue'] <= sales['gross_revenue']).all()

for item in cells:
    if item['cell_type'] == 'code':
        ast.parse(''.join(item['source']))
(ROOT / 'assessment.ipynb').write_text(json.dumps(notebook, indent=2) + '\n', encoding='utf-8')
print(f'Created assessment: {len(cells)} cells, {len(raw)} raw orders, {len(customers)} customers. Reference checks passed; answers omitted.')
