import logging
from typing import Optional
from fastapi import Cookie, HTTPException, status
from d_qyrtud.f_nnta708k import get_auth_manager
logger = logging.getLogger(__name__)

async def verify_auth_token(api_token):
    if not api_token:
        logger.warning('请求缺少认证 token（Cookie 中无 api_token）')
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='缺少认证 token，请在 Cookie 中添加 api_token')
    _var_var_0 = get_auth_manager()
    if not _var_var_0.verify_token(api_token):
        logger.warning('token 验证失败')
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail='认证失败，token 无效')
    logger.debug('token 验证成功')
    return api_token