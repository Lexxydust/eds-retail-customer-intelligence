import pandas as pd
from src.quality import quality_checks

def test_quality_checks_return_expected_dimensions():
    pos = pd.DataFrame([{
        "transaction_id":"T1","customer_id":"C1","product_id":"P1","store_id":"S1",
        "quantity":2,"unit_price":10,"total_amount":20,"transaction_timestamp":"2026-01-01"
    }])
    crm = {"customers":[{"customer_id":"C1"}],"products":[{"product_id":"P1"}],"stores":[{"store_id":"S1"}]}
    reviews = pd.DataFrame([{
        "review_id":"R1","customer_id":"C1","product_id":"P1","review_text":"bagus",
        "rating_stars":5,"review_timestamp":"2026-01-01"
    }])
    result = quality_checks(pos, crm, reviews)
    assert {"Completeness - transaction_id","Uniqueness - transaction_id","Accuracy - total_amount"}.issubset(set(result.check_name))
