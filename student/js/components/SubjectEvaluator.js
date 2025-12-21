/**
 * 学科评价组件
 * 负责处理动态学科的评价界面和数据管理
 * 支持从服务器获取学科配置
 */
class SubjectEvaluator {
    constructor() {
        // 默认配置（备用）
        this.defaultSubjects = {
            '主要学科': ['语文', '数学', '英语'],
            '理科': ['物理', '化学', '生物'],
            '文科': ['历史', '地理', '政治'],
            '艺体': ['音乐', '体育', '美术'],
            '其他': ['信息', '心理', '劳技', '通用', '其他']
        };
        
        this.defaultDimensions = [
            '教学态度', '教学内容', '教学方法', '组织教学', '仪表语言',
            '学生参与', '作业情况', '辅导答疑', '准备出勤', '教学效果'
        ];
        
        // 默认评价选项配置
        this.defaultOptions = {
            'A': { text: '优秀', score: 10 },
            'B': { text: '良好', score: 9 },
            'C': { text: '一般', score: 7 },
            'D': { text: '较差', score: 5 }
        };
        
        // 当前配置（从服务器加载）
        this.subjects = this.defaultSubjects;
        this.dimensions = this.defaultDimensions;
        this.options = this.defaultOptions;
        
        // 详细评价标准
        this.dimensionCriteria = {
            '教学态度': {
                'A': '认真负责',
                'B': '比较认真',
                'C': '态度一般',
                'D': '不认真负责'
            },
            '教学内容': {
                'A': '教学内容充实，较好地完成教学任务',
                'B': '教学内容较充实，基本完成教学任务',
                'C': '照本宣科，无深度',
                'D': '无计划，较随意'
            },
            '教学方法': {
                'A': '教法灵活，讲练结合，媒体使用合理',
                'B': '讲课明白，讲练结合，媒体使用较合理',
                'C': '讲课平淡，有时讲不清',
                'D': '教法单一，时有错误'
            },
            '组织教学': {
                'A': '对学生要求严格，课堂纪律很好',
                'B': '对学生要求较严格，课堂纪律良好',
                'C': '对学生要求一般，课堂纪律较好',
                'D': '只顾自己讲课，课堂纪律较乱'
            },
            '仪表语言': {
                'A': '仪表端庄、语言精练生动，板书规范',
                'B': '仪表得体、语言得当，板书规范',
                'C': '仪表较得体、语言较得当，板书较规范',
                'D': '仪表不得体，语言表达不清楚，板书凌乱'
            },
            '学生参与': {
                'A': '能积极调动多数学生参与教学活动',
                'B': '能调动学生参与教学活动',
                'C': '学生参与活动少',
                'D': '学生没有参与活动'
            },
            '作业情况': {
                'A': '精选作业，深度适宜，全面批改',
                'B': '作业适量，深度适宜，多数批改',
                'C': '作业很少，只对答案，批改很少',
                'D': '不布置作业，不批改作业'
            },
            '辅导答疑': {
                'A': '主动辅导，热心答疑',
                'B': '能辅导学习有困难的学生',
                'C': '有辅导，但回答问题不够仔细',
                'D': '辅导很不耐心，经常找不到老师'
            },
            '准备出勤': {
                'A': '教学用具准备齐全，不迟到，不早退',
                'B': '教学用具偶有不齐，偶有迟到',
                'C': '教学用具常准备不齐，迟到较多',
                'D': '课堂上经常做与教学无关的活动'
            },
            '教学效果': {
                'A': '兴趣、成绩提高，收获很大非常喜欢',
                'B': '兴趣、成绩有所提高，收获较大比较喜欢',
                'C': '有所收获，基本满意',
                'D': '收获不大，不太满意'
            }
        };
        
        // 存储评价数据
        this.evaluationData = {};
        this.configLoaded = false;
        
        this.container = null;
        this.changeCallback = null;
    }
    
    /**
     * 从服务器加载学科配置
     */
    async loadConfig() {
        try {
            const response = await fetch('/api/config');
            if (response.ok) {
                const config = await response.json();
                
                this.subjects = config.subjects || this.defaultSubjects;
                this.dimensions = config.dimensions || this.defaultDimensions;
                this.options = config.options || this.defaultOptions;
                
                this.configLoaded = true;
                console.log('学科配置加载成功:', config);
                
                // 重新初始化数据结构
                this.initializeData();
                
                return true;
            } else {
                console.warn('加载学科配置失败，使用默认配置');
                this.configLoaded = false;
                return false;
            }
        } catch (error) {
            console.error('加载学科配置出错:', error);
            this.configLoaded = false;
            return false;
        }
    }
    
    /**
     * 初始化评价数据结构
     */
    initializeData() {
        Object.values(this.subjects).flat().forEach(subject => {
            this.evaluationData[subject] = {};
            this.dimensions.forEach(dimension => {
                this.evaluationData[subject][dimension] = null;
            });
        });
    }
    
    /**
     * 渲染评价界面 - Tab版本
     */
    async render(container) {
        this.container = container;
        
        // 先加载配置
        const configLoaded = await this.loadConfig();
        
        if (!configLoaded) {
            console.warn('配置加载失败，使用默认配置');
        }
        
        const allSubjects = Object.values(this.subjects).flat();
        this.currentSubject = allSubjects[0]; // 默认显示第一个学科
        
        console.log(`渲染学科评价界面: ${allSubjects.length}个学科, ${this.dimensions.length}个维度`);
        
        const html = `
            <div class="subject-evaluator">
                <div class="subject-tabs">
                    ${allSubjects.map(subject => this.renderSubjectTab(subject)).join('')}
                </div>
                <div class="subject-content">
                    <div class="current-subject-header">
                        <div class="current-subject-title" id="current-subject-title">${this.currentSubject}</div>
                        <div class="current-subject-progress" id="current-subject-progress">
                            ${this.getSubjectProgressText(this.currentSubject)}
                        </div>
                    </div>
                    ${allSubjects.map(subject => this.renderSubjectPanel(subject)).join('')}
                </div>
            </div>
            
            <!-- 回到顶部按钮 -->
            <button id="back-to-top" class="back-to-top" title="回到顶部">
                ↑
            </button>
        `;
        
        container.innerHTML = html;
        this.bindEvents();
        this.updateTabStates();
        this.setupBackToTop();
        
        // 返回Promise表示渲染完成
        return Promise.resolve();
    }
    
    /**
     * 渲染学科Tab
     */
    renderSubjectTab(subject) {
        const isComplete = this.isSubjectComplete(subject);
        const isActive = subject === this.currentSubject;
        
        return `
            <button class="subject-tab ${isActive ? 'active' : ''} ${isComplete ? 'completed' : ''}" 
                    data-subject="${subject}">
                ${subject}
            </button>
        `;
    }
    
    /**
     * 渲染学科面板
     */
    renderSubjectPanel(subject) {
        const isActive = subject === this.currentSubject;
        
        return `
            <div class="subject-panel ${isActive ? 'active' : ''}" data-subject-panel="${subject}">
                <div class="dimensions">
                    ${this.dimensions.map(dimension => 
                        this.renderDimension(subject, dimension)
                    ).join('')}
                </div>
            </div>
        `;
    }
    
    /**
     * 渲染评价维度
     */
    renderDimension(subject, dimension) {
        const currentValue = this.evaluationData[subject][dimension];
        const criteria = this.dimensionCriteria[dimension] || {};
        
        return `
            <div class="dimension-item">
                <div class="dimension-title">${dimension}</div>
                <div class="options">
                    ${Object.entries(this.options).map(([key, option]) => `
                        <div class="option">
                            <input type="radio" 
                                   id="${subject}-${dimension}-${key}" 
                                   name="${subject}-${dimension}" 
                                   value="${key}"
                                   ${currentValue === key ? 'checked' : ''}>
                            <label for="${subject}-${dimension}-${key}" title="${criteria[key] || ''}">
                                ${key}. ${criteria[key] || option.text}
                            </label>
                        </div>
                    `).join('')}
                </div>
            </div>
        `;
    }
    
    /**
     * 绑定事件监听器
     */
    bindEvents() {
        // Tab切换
        document.querySelectorAll('.subject-tab').forEach(tab => {
            tab.addEventListener('click', (e) => {
                const subject = e.currentTarget.dataset.subject;
                this.switchToSubject(subject);
            });
        });
        
        // 评价选项变化
        document.querySelectorAll('input[type="radio"]').forEach(radio => {
            radio.addEventListener('change', (e) => {
                this.handleEvaluationChange(e);
            });
        });
        
        // 键盘导航支持
        document.addEventListener('keydown', (e) => {
            if (e.ctrlKey || e.metaKey) {
                const allSubjects = Object.values(this.subjects).flat();
                const currentIndex = allSubjects.indexOf(this.currentSubject);
                
                if (e.key === 'ArrowLeft' && currentIndex > 0) {
                    e.preventDefault();
                    this.switchToSubject(allSubjects[currentIndex - 1]);
                } else if (e.key === 'ArrowRight' && currentIndex < allSubjects.length - 1) {
                    e.preventDefault();
                    this.switchToSubject(allSubjects[currentIndex + 1]);
                }
            }
        });
    }
    
    /**
     * 切换到指定学科
     */
    switchToSubject(subject) {
        // 更新当前学科
        this.currentSubject = subject;
        
        // 更新Tab状态
        this.updateTabStates();
        
        // 更新面板显示
        this.updatePanelDisplay();
        
        // 更新标题和进度
        this.updateSubjectHeader();
    }
    
    /**
     * 更新Tab状态
     */
    updateTabStates() {
        document.querySelectorAll('.subject-tab').forEach(tab => {
            const subject = tab.dataset.subject;
            const isActive = subject === this.currentSubject;
            const isComplete = this.isSubjectComplete(subject);
            
            tab.className = `subject-tab ${isActive ? 'active' : ''} ${isComplete ? 'completed' : ''}`;
        });
    }
    
    /**
     * 更新面板显示
     */
    updatePanelDisplay() {
        document.querySelectorAll('.subject-panel').forEach(panel => {
            const subject = panel.dataset.subjectPanel;
            const isActive = subject === this.currentSubject;
            
            panel.className = `subject-panel ${isActive ? 'active' : ''}`;
        });
    }
    
    /**
     * 更新学科标题和进度
     */
    updateSubjectHeader() {
        const titleElement = document.getElementById('current-subject-title');
        const progressElement = document.getElementById('current-subject-progress');
        
        if (titleElement) {
            titleElement.textContent = this.currentSubject;
        }
        
        if (progressElement) {
            progressElement.innerHTML = this.getSubjectProgressText(this.currentSubject);
        }
    }
    
    /**
     * 获取学科进度文本和HTML
     */
    getSubjectProgressText(subject) {
        const completedDimensions = this.dimensions.filter(dimension => 
            this.evaluationData[subject][dimension] !== null
        ).length;
        
        const totalDimensions = this.dimensions.length;
        const isComplete = completedDimensions === totalDimensions;
        const percentage = (completedDimensions / totalDimensions) * 100;
        
        return `
            <div class="subject-progress-bar">
                <div class="subject-progress-fill" style="width: ${percentage}%"></div>
            </div>
            <div class="subject-progress-text">
                <span>${completedDimensions}/${totalDimensions} 个维度已评价</span>
                <span>${isComplete ? '✅ 已完成' : `${percentage.toFixed(0)}%`}</span>
            </div>
        `;
    }
    
    /**
     * 处理评价选择变化
     */
    handleEvaluationChange(event) {
        const [subject, dimension] = event.target.name.split('-');
        const value = event.target.value;
        
        this.evaluationData[subject][dimension] = value;
        this.updateSubjectCompletion(subject);
        this.notifyChange();
    }
    
    /**
     * 更新学科完成状态显示
     */
    updateSubjectCompletion(subject) {
        // 更新Tab状态
        this.updateTabStates();
        
        // 更新当前学科的进度显示
        if (subject === this.currentSubject) {
            this.updateSubjectHeader();
        }
    }
    
    /**
     * 检查学科是否完成评价
     */
    isSubjectComplete(subject) {
        return this.dimensions.every(dimension => 
            this.evaluationData[subject][dimension] !== null
        );
    }
    
    /**
     * 获取完成状态统计
     */
    getCompletionStatus() {
        const allSubjects = Object.values(this.subjects).flat();
        const totalItems = allSubjects.length * this.dimensions.length; // 170个选项
        
        let completedItems = 0;
        const incompleteItems = [];
        
        allSubjects.forEach(subject => {
            this.dimensions.forEach(dimension => {
                if (this.evaluationData[subject][dimension] !== null) {
                    completedItems++;
                } else {
                    incompleteItems.push({ subject, dimension });
                }
            });
        });
        
        return {
            totalItems,
            completedItems,
            incompleteItems,
            completionRate: completedItems / totalItems,
            isComplete: completedItems === totalItems
        };
    }
    
    /**
     * 获取评价数据
     */
    getEvaluationData() {
        // 转换为分数格式
        const scoreData = {};
        Object.keys(this.evaluationData).forEach(subject => {
            scoreData[subject] = {};
            Object.keys(this.evaluationData[subject]).forEach(dimension => {
                const option = this.evaluationData[subject][dimension];
                scoreData[subject][dimension] = option ? this.options[option].score : null;
            });
        });
        
        return {
            raw: this.evaluationData,
            scores: scoreData,
            completion: this.getCompletionStatus()
        };
    }
    
    /**
     * 设置数据变化回调
     */
    onDataChange(callback) {
        this.changeCallback = callback;
    }
    
    /**
     * 通知数据变化
     */
    notifyChange() {
        if (this.changeCallback) {
            this.changeCallback(this.getEvaluationData());
        }
    }
    
    /**
     * 重置所有评价数据
     */
    reset() {
        this.initializeData();
        if (this.container) {
            this.render(this.container);
        }
        this.notifyChange();
    }
    
    /**
     * 获取下一个未完成的学科
     */
    getNextIncompleteSubject() {
        const allSubjects = Object.values(this.subjects).flat();
        const currentIndex = allSubjects.indexOf(this.currentSubject);
        
        // 从当前学科的下一个开始查找
        for (let i = currentIndex + 1; i < allSubjects.length; i++) {
            if (!this.isSubjectComplete(allSubjects[i])) {
                return allSubjects[i];
            }
        }
        
        // 如果后面没有，从头开始查找
        for (let i = 0; i < currentIndex; i++) {
            if (!this.isSubjectComplete(allSubjects[i])) {
                return allSubjects[i];
            }
        }
        
        return null; // 所有学科都已完成
    }
    
    /**
     * 自动切换到下一个未完成的学科
     */
    goToNextIncomplete() {
        const nextSubject = this.getNextIncompleteSubject();
        if (nextSubject) {
            this.switchToSubject(nextSubject);
            return true;
        }
        return false; // 所有学科都已完成
    }
    
    /**
     * 跳转到指定的未完成项目
     */
    jumpToIncomplete(subject, dimension) {
        // 切换到对应的学科Tab
        this.switchToSubject(subject);
        
        // 等待界面更新后滚动到对应的维度
        setTimeout(() => {
            const dimensionElement = document.getElementById(`${subject}-${dimension}-A`);
            if (dimensionElement) {
                dimensionElement.scrollIntoView({ behavior: 'smooth', block: 'center' });
                // 高亮显示
                const dimensionItem = dimensionElement.closest('.dimension-item');
                if (dimensionItem) {
                    dimensionItem.style.backgroundColor = '#fff3cd';
                    setTimeout(() => {
                        dimensionItem.style.backgroundColor = '';
                    }, 2000);
                }
            }
        }, 100);
    }
    
    /**
     * 获取学科所属分组
     */
    getSubjectGroup(subject) {
        for (const [groupName, subjects] of Object.entries(this.subjects)) {
            if (subjects.includes(subject)) {
                return groupName;
            }
        }
        return null;
    }
    
    /**
     * 设置回到顶部按钮
     */
    setupBackToTop() {
        const backToTopBtn = document.getElementById('back-to-top');
        
        if (!backToTopBtn) return;
        
        // 监听滚动事件
        const handleScroll = () => {
            if (window.pageYOffset > 300) {
                backToTopBtn.classList.add('show');
            } else {
                backToTopBtn.classList.remove('show');
            }
        };
        
        // 点击回到顶部
        const scrollToTop = () => {
            window.scrollTo({
                top: 0,
                behavior: 'smooth'
            });
        };
        
        // 绑定事件
        window.addEventListener('scroll', handleScroll);
        backToTopBtn.addEventListener('click', scrollToTop);
        
        // 初始检查
        handleScroll();
    }
}