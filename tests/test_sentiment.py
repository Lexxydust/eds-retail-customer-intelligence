from src.sentiment import analyze_sentiment

def test_positive_sentiment():
    score, label = analyze_sentiment("Produk bagus dan pengiriman cepat")
    assert score > 0
    assert label == "positive"

def test_negative_sentiment():
    score, label = analyze_sentiment("Produk rusak dan pelayanan buruk")
    assert score < 0
    assert label == "negative"

def test_neutral_sentiment():
    score, label = analyze_sentiment("Barang sudah diterima")
    assert score == 0
    assert label == "neutral"
