from main import find_over_limit_devices

def test_find_over_limit_devices_returns_only_ids_above_limit():
    measurements = [{"device_id" : "101", "temperature" : "100", "limit" : "70"},
                    {"device_id" : "102", "temperature" : "70", "limit" : "70"},
                    {"device_id" : "103", "temperature" : "62.3", "limit" : "70"}
                    ]
    assert find_over_limit_devices(measurements) == ["101"]


def test_find_over_limit_devices_preserves_input_rows():    
    rows = [{"device_id" : "101", "temperature" : "100", "limit" : "70"},
            {"device_id" : "102", "temperature" : "70", "limit" : "70"},
            {"device_id" : "103", "temperature" : "62.3", "limit" : "70"}
            ]
    
    result = find_over_limit_devices(rows)

    assert result == ["101"]
    assert rows[0]["temperature"] == "100"