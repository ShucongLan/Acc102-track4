"""
启动脚本：自动创建 .streamlit/config.toml，然后启动应用
用法：python3 start.py
"""
import subprocess
import sys
import pathlib

# 自动创建主题配置
cfg_dir = pathlib.Path(".streamlit")
cfg_file = cfg_dir / "config.toml"
cfg_dir.mkdir(exist_ok=True)
cfg_file.write_text(
    "[theme]\n"
    'base = "light"\n'
    'primaryColor = "#3b82f6"\n'
    'backgroundColor = "#f0f4f8"\n'
    'secondaryBackgroundColor = "#ffffff"\n'
    'textColor = "#1e293b"\n'
    'font = "sans serif"\n',
    encoding="utf-8",
)
print("✅ 配置文件已就绪，正在启动应用...")

# 启动 Streamlit
subprocess.run([sys.executable, "-m", "streamlit", "run", "app.py"])
