"""
测试不同的模型加载方法
"""
import os
import sys
import importlib
from stable_baselines3 import PPO
import torch

SIM_FOLDER = os.path.normpath("simulators/mobl_arms_index_pointing")
CHECKPOINT = "model_95000000_steps.zip"

def test_load_methods():
    """测试不同的加载方法"""
    
    # 检查环境
    print("="*70)
    print("环境检查")
    print("="*70)
    print(f"PyTorch版本: {torch.__version__}")
    print(f"CUDA可用: {torch.cuda.is_available()}")
    print(f"stable-baselines3版本: {PPO.__module__}")
    
    # 设置路径
    if SIM_FOLDER not in sys.path:
        sys.path.insert(0, SIM_FOLDER)
    
    try:
        importlib.import_module("mobl_arms_index_pointing")
        print("[OK] 模块导入成功")
    except ImportError as e:
        print(f"[WARN] 模块导入警告: {e}")
    
    checkpoint_path = os.path.join(SIM_FOLDER, 'checkpoints', CHECKPOINT)
    if not os.path.exists(checkpoint_path):
        print(f"[ERROR] Checkpoint文件不存在: {checkpoint_path}")
        return None
    
    print(f"\n[INFO] Checkpoint文件: {checkpoint_path}")
    print(f"[INFO] 文件大小: {os.path.getsize(checkpoint_path) / 1024 / 1024:.2f} MB")
    
    # 方法1: 直接加载
    print("\n" + "="*70)
    print("方法1: 直接加载 (PPO.load)")
    print("="*70)
    try:
        model = PPO.load(checkpoint_path)
        print("[OK] 方法1成功！")
        return model
    except Exception as e:
        print(f"[FAIL] 方法1失败: {type(e).__name__}: {str(e)[:200]}")
    
    # 方法2: 使用CPU设备
    print("\n" + "="*70)
    print("方法2: 强制使用CPU设备")
    print("="*70)
    try:
        model = PPO.load(checkpoint_path, device='cpu')
        print("[OK] 方法2成功！")
        return model
    except Exception as e:
        print(f"[FAIL] 方法2失败: {type(e).__name__}: {str(e)[:200]}")
    
    # 方法3: 使用map_location
    print("\n" + "="*70)
    print("方法3: 使用map_location参数")
    print("="*70)
    try:
        # 尝试手动加载权重
        import zipfile
        import pickle
        import base64
        
        with zipfile.ZipFile(checkpoint_path, 'r') as archive:
            # 读取数据
            data = archive.read('data')
            data = pickle.loads(data)
            
            # 尝试修复设备问题
            if 'policy' in data and 'policy_kwargs' in data['policy']:
                print("[INFO] 找到policy数据")
            
        # 使用custom_objects
        model = PPO.load(checkpoint_path, custom_objects={'learning_rate': 0.0, 'lr_schedule': lambda _: 0.0})
        print("[OK] 方法3成功！")
        return model
    except Exception as e:
        print(f"[FAIL] 方法3失败: {type(e).__name__}: {str(e)[:200]}")
    
    # 方法4: 降级PyTorch建议
    print("\n" + "="*70)
    print("方法4: 版本兼容性建议")
    print("="*70)
    print("[INFO] 当前PyTorch版本可能太新")
    print("[INFO] 项目要求: torch==2.0.0 (根据setup.py)")
    print("[INFO] 建议操作:")
    print("  1. 降级PyTorch: conda install pytorch==2.0.0 -c pytorch")
    print("  2. 或使用Docker环境（如果有）")
    print("  3. 或重新训练模型（使用当前环境）")
    
    return None


if __name__ == "__main__":
    model = test_load_methods()
    if model:
        print("\n" + "="*70)
        print("[SUCCESS] 模型加载成功！")
        print("="*70)
        print(f"模型类型: {type(model)}")
        print(f"训练步数: {model.num_timesteps}")
    else:
        print("\n" + "="*70)
        print("[FAIL] 所有加载方法都失败了")
        print("="*70)
        print("\n建议:")
        print("1. 检查PyTorch版本兼容性")
        print("2. 尝试降级PyTorch到2.0.0")
        print("3. 或者使用随机动作演示（仍然可以展示模型功能）")

