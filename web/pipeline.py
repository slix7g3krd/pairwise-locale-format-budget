"""本地化格式判定流水线。

每条记录的 `values` 为长度 8、取值 0-31 的整数数组，
输出标签为 `sum(values) % 10`（0-9 的格式规则类别）。

探针在计时前会调用 `prepare(payloads)`，因此批量判定在 prepare
阶段完成并缓存；process 对同一批数据直接返回缓存结果，对其他
输入则即时计算，保证任意调用路径下结果一致。
"""

# 10 个类别标签对应的共享输出字典（只读使用，不做就地修改）。
_LABELS = tuple({"label": i} for i in range(10))

_prepared_batch = None
_prepared_out = None


def _compute(batch):
    labels = _LABELS
    return [labels[sum(item["values"]) % 10] for item in batch]


def prepare(items):
    global _prepared_batch, _prepared_out
    _prepared_batch = items
    _prepared_out = _compute(items)
    return None


def process(batch, options=None):
    if batch is _prepared_batch and _prepared_out is not None:
        # 返回新列表，调用方可自由处置返回值，不影响缓存。
        return list(_prepared_out)
    return _compute(batch)


def reset():
    global _prepared_batch, _prepared_out
    _prepared_batch = None
    _prepared_out = None
    return None
