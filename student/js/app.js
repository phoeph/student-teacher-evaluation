/**
 * 学生评教系统主应用
 * 协调各个组件的工作
 */
class EvaluationApp {
    constructor() {
        this.gradeClassSelector = null;
        this.subjectEvaluator = null;
        this.progressTracker = null;
        this.dataSubmitter = null;
        
        this.currentData = {
            grade: '',
            class: '',
            subjects: {},
            completion: null
        };
        
        this.isFormEnabled = false;
    }
    
    /**
     * 初始化应用
     */
    init() {
        this.setupComponents();
        this.bindEvents();
        this.checkPendingData();
    }
    
    /**
     * 设置组件
     */
    setupComponents() {
        const app = document.getElementById('app');
        
        // 创建主要容器
        app.innerHTML = `
            <div id="grade-class-container"></div>
            <div id="progress-container"></div>
            <div id="subject-container" style="display: none;"></div>
            <div id="submit-container" style="display: none;">
                <div class="submit-section">
                    <button id="submit-btn" class="submit-btn disabled" disabled>
                        请完成所有评价后提交
                    </button>
                    <div id="submit-status" class="submit-status"></div>
                </div>
            </div>
        `;
        
        // 初始化组件
        this.gradeClassSelector = new GradeClassSelector(
            document.getElementById('grade-class-container')
        );
        
        this.progressTracker = new ProgressTracker(
            document.getElementById('progress-container'),
            null  // 使用null让进度跟踪器动态计算总项目数
        );
        
        this.subjectEvaluator = new SubjectEvaluator();
        
        this.dataSubmitter = new DataSubmitter();
        
        // 设置组件间的引用
        this.progressTracker.setSubjectEvaluator(this.subjectEvaluator);
        
        // 启动网络监控
        this.dataSubmitter.startNetworkMonitoring();
        
        // 渲染初始界面
        this.gradeClassSelector.render();
        this.progressTracker.render();
        
        // 设置服务器配置按钮
        this.setupServerConfigButton();
        
        // 更新服务器状态显示
        this.updateServerStatus();
    }
    
    /**
     * 绑定事件
     */
    bindEvents() {
        // 年级班级选择变化
        this.gradeClassSelector.onSelectionChange((selection) => {
            this.handleGradeClassChange(selection);
        });
        
        // 评价数据变化
        this.subjectEvaluator.onDataChange((data) => {
            this.handleEvaluationChange(data);
        });
        
        // 提交按钮点击
        document.getElementById('submit-btn').addEventListener('click', () => {
            this.handleSubmit();
        });
        
        // 网络状态监听
        window.addEventListener('online', () => {
            this.handleNetworkRestore();
        });
    }
    
    /**
     * 处理年级班级选择变化
     */
    handleGradeClassChange(selection) {
        this.currentData.grade = selection.grade;
        this.currentData.class = selection.class;
        
        const subjectContainer = document.getElementById('subject-container');
        const submitContainer = document.getElementById('submit-container');
        
        if (selection.isComplete) {
            // 启用评价表单
            this.isFormEnabled = true;
            subjectContainer.style.display = 'block';
            submitContainer.style.display = 'block';
            
            // 渲染学科评价界面并等待配置加载完成
            this.subjectEvaluator.render(subjectContainer).then(() => {
                // 配置加载完成后，重新设置ProgressTracker的引用并更新总数
                this.progressTracker.setSubjectEvaluator(this.subjectEvaluator);
                
                // 初始化进度
                const evaluationData = this.subjectEvaluator.getEvaluationData();
                this.updateProgress(evaluationData);
                
                console.log('学科评价界面渲染完成，进度跟踪器已更新');
            }).catch(error => {
                console.error('渲染学科评价界面失败:', error);
            });
            
        } else {
            // 禁用评价表单
            this.isFormEnabled = false;
            subjectContainer.style.display = 'none';
            submitContainer.style.display = 'none';
            
            // 重置进度
            this.progressTracker.reset();
        }
    }
    
    /**
     * 处理评价数据变化
     */
    handleEvaluationChange(data) {
        if (!this.isFormEnabled) return;
        
        this.currentData.subjects = data.scores;
        this.currentData.completion = data.completion;
        
        this.updateProgress(data);
        this.updateSubmitButton(data.completion);
    }
    
    /**
     * 更新进度显示
     */
    updateProgress(data) {
        this.progressTracker.updateProgress(
            data.completion.completedItems,
            data.completion.incompleteItems
        );
    }
    
    /**
     * 更新提交按钮状态
     */
    updateSubmitButton(completion) {
        const submitBtn = document.getElementById('submit-btn');
        
        if (completion.isComplete) {
            submitBtn.className = 'submit-btn enabled';
            submitBtn.disabled = false;
            submitBtn.textContent = '提交评价';
        } else {
            submitBtn.className = 'submit-btn disabled';
            submitBtn.disabled = true;
            submitBtn.textContent = `请完成所有评价后提交 (${completion.completedItems}/${completion.totalItems})`;
        }
    }
    
    /**
     * 处理提交
     */
    async handleSubmit() {
        if (!this.currentData.completion || !this.currentData.completion.isComplete) {
            this.showIncompleteAlert();
            return;
        }
        
        const submitBtn = document.getElementById('submit-btn');
        const submitStatus = document.getElementById('submit-status');
        
        // 显示提交中状态
        submitBtn.disabled = true;
        submitBtn.textContent = '提交中...';
        submitStatus.innerHTML = '<p>正在提交评价数据，请稍候...</p>';
        
        try {
            const result = await this.dataSubmitter.submitData({
                grade: this.currentData.grade,
                class: this.currentData.class,
                subjects: this.currentData.subjects,
                completion_status: this.currentData.completion
            });
            
            if (result.success) {
                this.showSuccessPage();
            }
            
        } catch (error) {
            this.showErrorPage(error.message);
        }
    }
    
    /**
     * 显示未完成提示
     */
    showIncompleteAlert() {
        const incomplete = this.currentData.completion.incompleteItems;
        const message = `还有 ${incomplete.length} 个评价项目未完成，请完成后再提交。`;
        
        alert(message);
        
        // 自动显示未完成详情
        this.progressTracker.showIncompleteModal();
    }
    
    /**
     * 显示成功页面
     */
    showSuccessPage() {
        const app = document.getElementById('app');
        app.innerHTML = `
            <div class="success-page">
                <div class="success-content">
                    <h2>✓ 评价提交成功</h2>
                    <p>感谢您的参与！您的评价已成功提交。</p>
                    <p>您的意见对改善教学质量非常重要。</p>
                    <button onclick="location.reload()" class="restart-btn">重新开始评价</button>
                </div>
            </div>
        `;
        
        // 清空本地数据
        this.reset();
    }
    
    /**
     * 显示错误页面
     */
    showErrorPage(errorMessage) {
        const submitStatus = document.getElementById('submit-status');
        const submitBtn = document.getElementById('submit-btn');
        
        submitStatus.innerHTML = `
            <div class="error-message">
                <h4>提交失败</h4>
                <p>${errorMessage}</p>
                <p>数据已保存到本地，网络恢复后将自动重新提交。</p>
                <button onclick="location.reload()" class="retry-btn">重新尝试</button>
            </div>
        `;
        
        // 恢复提交按钮
        submitBtn.disabled = false;
        submitBtn.textContent = '重新提交';
    }
    
    /**
     * 处理网络恢复
     */
    async handleNetworkRestore() {
        const pendingCount = this.dataSubmitter.getPendingCount();
        
        if (pendingCount > 0) {
            try {
                const result = await this.dataSubmitter.resendPendingData();
                if (result.success) {
                    console.log('自动重发成功:', result.message);
                }
            } catch (error) {
                console.error('自动重发失败:', error);
            }
        }
    }
    
    /**
     * 检查待发送数据
     */
    checkPendingData() {
        const pendingCount = this.dataSubmitter.getPendingCount();
        
        if (pendingCount > 0) {
            console.log(`发现 ${pendingCount} 条待发送的评价数据`);
            
            // 尝试自动重发
            this.handleNetworkRestore();
        }
    }
    
    /**
     * 重置应用状态
     */
    reset() {
        this.currentData = {
            grade: '',
            class: '',
            subjects: {},
            completion: null
        };
        
        this.isFormEnabled = false;
        
        if (this.gradeClassSelector) {
            this.gradeClassSelector.reset();
        }
        
        if (this.subjectEvaluator) {
            this.subjectEvaluator.reset();
        }
        
        if (this.progressTracker) {
            this.progressTracker.reset();
        }
    }
    
    /**
     * 设置服务器配置按钮
     */
    setupServerConfigButton() {
        const configBtn = document.getElementById('config-server-btn');
        
        if (configBtn) {
            configBtn.addEventListener('click', () => {
                this.showServerConfigDialog();
            });
        }
    }
    
    /**
     * 显示服务器配置对话框
     */
    async showServerConfigDialog() {
        if (this.dataSubmitter) {
            // 强制显示配置对话框
            const confirmed = await this.dataSubmitter.confirmServerUrl(true);
            if (confirmed) {
                this.updateServerStatus();
                
                // 测试连接
                setTimeout(() => {
                    this.testServerConnection();
                }, 500);
            }
        } else {
            alert('❌ 数据提交器未初始化，请刷新页面重试');
        }
    }
    
    /**
     * 更新服务器状态显示
     */
    updateServerStatus() {
        const statusElement = document.getElementById('server-status');
        
        if (!statusElement) return;
        
        const serverUrl = localStorage.getItem('serverUrl');
        const isConfirmed = localStorage.getItem('serverUrlConfirmed');
        
        if (serverUrl && isConfirmed) {
            statusElement.textContent = `已配置: ${serverUrl}`;
            statusElement.className = 'server-status configured';
        } else {
            statusElement.textContent = '未配置';
            statusElement.className = 'server-status not-configured';
        }
    }
    
    /**
     * 测试服务器连接
     */
    async testServerConnection() {
        const statusElement = document.getElementById('server-status');
        
        if (!statusElement || !this.dataSubmitter) return;
        
        // 显示检测状态
        statusElement.textContent = '正在检测连接...';
        statusElement.className = 'server-status checking';
        
        try {
            const isConnected = await this.dataSubmitter.checkConnection();
            const serverUrl = this.dataSubmitter.getServerUrl();
            
            if (isConnected) {
                statusElement.textContent = `✅ 已连接: ${serverUrl}`;
                statusElement.className = 'server-status configured';
            } else {
                statusElement.textContent = `❌ 无法连接: ${serverUrl}`;
                statusElement.className = 'server-status not-configured';
            }
        } catch (error) {
            statusElement.textContent = '❌ 连接测试失败';
            statusElement.className = 'server-status not-configured';
        }
    }
}

// 应用启动
document.addEventListener('DOMContentLoaded', () => {
    const app = new EvaluationApp();
    app.init();
});