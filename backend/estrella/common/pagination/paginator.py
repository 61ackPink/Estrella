"""
-*- coding: utf-8 -*-
@File  : paginator.py
@Author: 61ackPink
@Time : 2026/12/30 14:30
@Desc : 通用分页器
"""

from django.core.paginator import EmptyPage, Paginator

from estrella.common.responses import BusinessException, CommonCode


# 默认每页数量
DEFAULT_PAGE_SIZE = 20

# 最大每页数量
MAX_PAGE_SIZE = 100


def _parse_page_params(params=None) -> tuple[int, int]:
    """解析并校验分页参数"""

    if params is None:
        params = {}

    # 获取分页参数，未传入时使用默认值
    page = params.get("page", 1)
    page_size = params.get("page_size", DEFAULT_PAGE_SIZE)

    # 将请求参数转换为整数
    try:
        # 只允许整数和字符串
        if type(page) not in (int, str) or type(page_size) not in (int, str):
            raise BusinessException(
                code=CommonCode.VALIDATION_ERROR,
                message="页码和每页数量必须为整数",
            )

        page = int(page)
        page_size = int(page_size)
    except (TypeError, ValueError) as exc:
        raise BusinessException(
            code=CommonCode.VALIDATION_ERROR,
            message="页码和每页数量必须为整数",
        ) from exc

    # 校验页码
    if page < 1:
        raise BusinessException(
            code=CommonCode.VALIDATION_ERROR,
            message="页码必须大于 0",
        )

    # 校验每页数量
    if page_size < 1:
        raise BusinessException(
            code=CommonCode.VALIDATION_ERROR,
            message="每页数量必须大于 0",
        )

    # 超过最大数量时，使用最大允许值
    page_size = min(page_size, MAX_PAGE_SIZE)

    return page, page_size


def paginate(data, params=None) -> dict:
    """
    对数据进行分页。

    :param data: 待分页的数据
    :param params: 分页参数，支持字典和 request.query_params
    :return: 当前页数据及分页信息
    :raises BusinessException: 分页参数错误或页码不存在
    """

    # 解析分页参数
    page, page_size = _parse_page_params(params)

    # 创建分页器
    paginator = Paginator(data, page_size)

    # 获取当前页数据
    try:
        current_page = paginator.page(page)
    except EmptyPage as exc:
        raise BusinessException(
            code=CommonCode.NOT_FOUND,
            message="请求的页码不存在",
        ) from exc

    # 组装分页结果
    return {
        "items": current_page.object_list,
        "pagination": {
            "page": current_page.number,
            "page_size": paginator.per_page,
            "total": paginator.count,
            "total_pages": paginator.num_pages,
        },
    }