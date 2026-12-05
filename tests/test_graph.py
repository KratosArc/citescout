from citescout.graph import route_after_critic


def test_routing():
    assert route_after_critic({"needs_more": True}) == "searcher"
    assert route_after_critic({"needs_more": False}) == "writer"
    assert route_after_critic({}) == "writer"