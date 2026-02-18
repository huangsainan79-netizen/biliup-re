import hashlib
import logging
import os
import subprocess
import json

logger = logging.getLogger('biliup')

class DouyinDanmakuUtils:
    @staticmethod
    def load_webmssdk(js_file: str):
        dir_path = os.path.dirname(os.path.realpath(__file__))
        js_path = os.path.join(dir_path, js_file)
        with open(js_path, 'r', encoding='utf-8') as f:
            return f.read()

    @staticmethod
    def get_user_unique_id() -> str:
        import random
        return str(random.randint(7300000000000000000, 7999999999999999999))

    @staticmethod
    def get_x_ms_stub(params: dict) -> str:
        sig_params = ','.join([f'{k}={v}' for k, v in params.items()])
        return hashlib.md5(sig_params.encode()).hexdigest()

    @staticmethod
    def get_signature(x_ms_stub: str):
        dir_path = os.path.dirname(os.path.realpath(__file__))
        js_path = os.path.join(dir_path, 'webmssdk.js')
        try:
            result = subprocess.run(
                ['node', '-e', f'''
const {{ get_sign }} = require('{js_path}');
console.log(get_sign('{x_ms_stub}'));
'''],
                capture_output=True,
                text=True,
                timeout=10
            )
            if result.returncode == 0:
                signature = result.stdout.strip()
                logger.info(f"签名计算成功: {signature}")
                return signature
            else:
                logger.error(f"Node.js 执行失败: {result.stderr}")
        except subprocess.TimeoutExpired:
            logger.error("Node.js 执行超时")
        except FileNotFoundError:
            logger.error("未找到 Node.js，请确保已安装 Node.js")
        except Exception as e:
            logger.error(f"get_signature error: {e}")
            import traceback
            logger.error(traceback.format_exc())
        return "00000000"