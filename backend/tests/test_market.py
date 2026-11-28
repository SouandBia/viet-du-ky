from app.modules.market.service import FixtureFeed, Signal, prices, resolve_signal


class Old:
    def read(self, location, slot):
        return Signal("stale", slot - 365 * 86400, "rain", 0.2, 0)


class Wild:
    def read(self, location, slot):
        return Signal("test", slot, "sun", 10, 100)


def test_determinism_fallback_and_bounds():
    slot = 1700000000
    assert resolve_signal(Old(), "hai-ninh", slot).source == "fixture-fallback-v1"
    assert resolve_signal(FixtureFeed(), "hai-ninh", slot) == resolve_signal(
        FixtureFeed(), "hai-ninh", slot
    )
    signal = resolve_signal(Wild(), "hai-ninh", slot)
    assert (signal.trend, signal.season) == (0.15, 0.15)
    for stock in [0, 10, 100, 10000]:
        raw, market, demand = prices(signal, stock, 1)
        assert 2 <= raw <= 5
        assert 14 <= market <= 24
        assert 0.75 <= demand <= 1.25
