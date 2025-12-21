/**
 * 进度跟踪器组件
 * 负责显示评价进度和未完成项目提示
 * 支持动态计算总项目数
 */
class ProgressTracker {
    constructor(container, totalItems = null) {
        this.container = container;
        this.totalItems = totalItems; // 如果为null，将从SubjectEvaluator动态获取
        this.completedItems = 0;
        this.incompleteItems = [];
        this.subjectEvaluator = null;
    }
    
    /**
     * 设置学科评价器引用
     */
    setSubjectEvaluator(evaluator) {
        this.subjectEvaluator = evaluator;
        // 如果没有设置totalItems，从evaluator动态获取
        if (this.totalItems === null && evaluator) {
            this.updateTotalItems();
        }
    }
    
    /**
     * 动态更新总项目数
     */
    updateTotalItems() {
        if (this.subjectEvaluator) {
            const allSubjects = Object.values(this.subjectEvaluator.subjects).flat();
            const dimensionCount = this.subjectEvaluator.dimensions.length;
            this.totalItems = allSubjects.length * dimensionCount;
            console.log(`进度跟踪器：动态计算总项目数 = ${allSubjects.length} 学科 × ${dimensionCount} 维度 = ${this.totalItems}`);
        }
    }
    
    /**
     * 渲染进度跟踪界面
     */
    render() {
        // 确保有正确的总项目数
        if (this.totalItems === null) {
            this.updateTotalItems();
        }
        
        const displayTotal = this.totalItems || 0; // 不使用备用值，等待动态计算
        
        const html = `
            <div class="progress-tracker">
                <div class="progress-info">
                    <span class="progress-text">评价进度：<span id="progress-count">0</span>/<span id="progress-total">${displayTotal}</span></span>
                    <span class="progress-percentage">0%</span>
                </div>
                <div class="progress-bar">
                    <div class="progress-fill" id="progress-fill" style="width: 0%"></div>
                </div>
                <div class="incomplete-info" id="incomplete-info" style="display: none;">
                    <p>还有未完成的评价项目，请点击查看详情</p>
                    <button id="show-incomplete-btn" class="show-incomplete-btn">查看未完成项目</button>
                </div>
            </div>
            
            <!-- 未完成项目模态框 -->
            <div id="incomplete-modal" class="modal">
                <div class="modal-content">
                    <div class="modal-header">
                        <span class="modal-title">未完成的评价项目</span>
                        <span class="close" id="close-modal">&times;</span>
                    </div>
                    <div class="modal-body">
                        <p>以下学科和维度还未完成评价，请点击跳转：</p>
                        <div id="incomplete-list" class="incomplete-list"></div>
                    </div>
                </div>
            </div>
        `;
        
        this.container.innerHTML = html;
        this.bindEvents();
    }
    
    /**
     * 绑定事件监听器
     */
    bindEvents() {
        const showIncompleteBtn = document.getElementById('show-incomplete-btn');
        const modal = document.getElementById('incomplete-modal');
        const closeModal = document.getElementById('close-modal');
        
        // 显示未完成项目模态框
        if (showIncompleteBtn) {
            showIncompleteBtn.addEventListener('click', () => {
                this.showIncompleteModal();
            });
        }
        
        // 关闭模态框
        if (closeModal) {
            closeModal.addEventListener('click', () => {
                modal.style.display = 'none';
            });
        }
        
        // 点击模态框外部关闭
        window.addEventListener('click', (event) => {
            if (event.target === modal) {
                modal.style.display = 'none';
            }
        });
    }
    
    /**
     * 更新进度显示
     */
    updateProgress(completedCount, incompleteList) {
        this.completedItems = completedCount;
        this.incompleteItems = incompleteList || [];
        
        // 确保有正确的总项目数
        if (this.totalItems === null) {
            this.updateTotalItems();
        }
        
        const currentTotal = this.totalItems || 0; // 不使用备用值
        const percentage = currentTotal > 0 ? Math.round((completedCount / currentTotal) * 100) : 0;
        
        // 更新进度文本
        const progressCount = document.getElementById('progress-count');
        const progressTotal = document.getElementById('progress-total');
        const progressPercentage = document.querySelector('.progress-percentage');
        const progressFill = document.getElementById('progress-fill');
        
        if (progressCount) progressCount.textContent = completedCount;
        if (progressTotal) progressTotal.textContent = currentTotal;
        if (progressPercentage) progressPercentage.textContent = `${percentage}%`;
        if (progressFill) progressFill.style.width = `${percentage}%`;
        
        // 显示/隐藏未完成信息
        const incompleteInfo = document.getElementById('incomplete-info');
        if (incompleteInfo) {
            incompleteInfo.style.display = this.incompleteItems.length > 0 ? 'block' : 'none';
        }
    }
    
    /**
     * 显示未完成项目模态框
     */
    showIncompleteModal() {
        const modal = document.getElementById('incomplete-modal');
        const incompleteList = document.getElementById('incomplete-list');
        
        if (!incompleteList) return;
        
        // 按学科分组未完成项目
        const groupedIncomplete = this.groupIncompleteBySubject();
        
        const html = Object.entries(groupedIncomplete).map(([subject, dimensions]) => `
            <div class="incomplete-subject">
                <h4>${subject} (${dimensions.length}个维度未完成)</h4>
                <div class="incomplete-dimensions">
                    ${dimensions.map(dimension => `
                        <div class="incomplete-item" 
                             data-subject="${subject}" 
                             data-dimension="${dimension}">
                            ${dimension}
                        </div>
                    `).join('')}
                </div>
            </div>
        `).join('');
        
        incompleteList.innerHTML = html;
        
        // 绑定跳转事件
        incompleteList.querySelectorAll('.incomplete-item').forEach(item => {
            item.addEventListener('click', () => {
                const subject = item.dataset.subject;
                const dimension = item.dataset.dimension;
                this.jumpToIncomplete(subject, dimension);
                modal.style.display = 'none';
            });
        });
        
        modal.style.display = 'block';
    }
    
    /**
     * 按学科分组未完成项目
     */
    groupIncompleteBySubject() {
        const grouped = {};
        
        this.incompleteItems.forEach(item => {
            if (!grouped[item.subject]) {
                grouped[item.subject] = [];
            }
            grouped[item.subject].push(item.dimension);
        });
        
        return grouped;
    }
    
    /**
     * 跳转到未完成项目
     */
    jumpToIncomplete(subject, dimension) {
        if (this.subjectEvaluator) {
            this.subjectEvaluator.jumpToIncomplete(subject, dimension);
        }
    }
    
    /**
     * 获取当前进度信息
     */
    getProgressInfo() {
        return {
            totalItems: this.totalItems || 0,
            completedItems: this.completedItems,
            incompleteItems: this.incompleteItems,
            completionRate: (this.totalItems && this.totalItems > 0) ? this.completedItems / this.totalItems : 0,
            isComplete: (this.totalItems && this.totalItems > 0) ? this.completedItems === this.totalItems : false
        };
    }
    
    /**
     * 重置进度
     */
    reset() {
        this.updateProgress(0, []);
    }
}