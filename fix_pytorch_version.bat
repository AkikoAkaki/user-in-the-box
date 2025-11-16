@echo off
REM 降级PyTorch到2.0.0的Windows批处理脚本

echo ========================================
echo 降级PyTorch到2.0.0
echo ========================================
echo.

echo 1. 激活uitb环境...
call conda activate uitb

echo.
echo 2. 检查当前PyTorch版本...
python -c "import torch; print('当前版本:', torch.__version__)"

echo.
echo 3. 卸载当前PyTorch...
conda uninstall pytorch -y

echo.
echo 4. 安装PyTorch 2.0.0 (CPU版本)...
conda install pytorch==2.0.0 cpuonly -c pytorch -y

echo.
echo 5. 验证安装...
python -c "import torch; print('新版本:', torch.__version__)"

echo.
echo 6. 测试模型加载...
python load_model_test.py

echo.
echo ========================================
echo 完成！
echo ========================================
pause

