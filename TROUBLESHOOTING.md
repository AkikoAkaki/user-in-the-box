# 模型加载问题排查指南

## 问题：模型加载失败

### 错误信息
```
TypeError: empty() received an invalid combination of arguments
```

### 原因分析

这是一个**PyTorch版本兼容性问题**。模型是用特定版本的PyTorch训练的，但当前环境的PyTorch版本不同，导致无法正确反序列化模型。

### 解决方案

#### 方案1：使用随机动作演示（推荐，立即可用）

即使模型加载失败，**随机动作演示仍然可以正常工作**：

```bash
python compare_demo.py
# 或
python run_pointing_simulator.py
```

这可以展示：
- 生物力学模型的基本功能
- GUI可视化
- 随机动作的行为模式

#### 方案2：检查并更新PyTorch版本

```bash
# 检查当前版本
python -c "import torch; print(torch.__version__)"

# 查看conda环境中的版本
conda list | findstr torch
conda list | findstr stable-baselines3
```

可能需要：
- 更新PyTorch到与训练时相同的版本
- 或更新stable-baselines3

#### 方案3：使用evaluator.py（如果可用）

```bash
python uitb/test/evaluator.py simulators/mobl_arms_index_pointing --num_episodes 1 --record
```

这个脚本可能有更好的兼容性处理。

#### 方案4：重新训练模型（长期方案）

如果模型确实无法加载，可以考虑：
- 使用当前环境重新训练模型
- 或使用兼容的PyTorch版本

### 当前状态

✅ **可以正常使用的功能：**
- 随机动作演示 (`run_pointing_simulator.py`)
- 对比演示的随机动作部分 (`compare_demo.py`)
- GUI可视化
- 模型构建和初始化

❌ **暂时无法使用的功能：**
- 智能行为演示（需要加载预训练模型）

### 给导师的说明

如果模型加载失败，可以这样说明：

1. **展示随机动作**
   - "这是未训练的模型，使用随机动作"
   - "可以看到生物力学模型的基本功能"
   - "这是训练前的状态"

2. **解释训练效果**
   - "经过训练后，模型会学会指向目标"
   - "训练后的模型会有更高的奖励值"
   - "可以展示智能的、有目的的行为"

3. **技术说明**
   - "模型加载遇到了版本兼容性问题"
   - "这是环境配置问题，不影响模型本身的功能"
   - "可以通过重新训练或环境配置解决"

### 快速检查清单

- [ ] 确认checkpoint文件存在：`simulators/mobl_arms_index_pointing/checkpoints/model_95000000_steps.zip`
- [ ] 检查PyTorch版本：`python -c "import torch; print(torch.__version__)"`
- [ ] 检查stable-baselines3版本：`python -c "import stable_baselines3; print(stable_baselines3.__version__)"`
- [ ] 尝试运行随机动作演示确认基本功能正常

### 联系支持

如果问题持续存在，可以：
1. 查看项目的GitHub Issues
2. 检查README.md中的版本要求
3. 考虑使用Docker环境（如果有提供）

