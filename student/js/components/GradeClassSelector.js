/**
 * 年级班级选择器组件
 * 负责处理年级和班级的选择逻辑
 */
class GradeClassSelector {
    constructor(container) {
        this.container = container;
        this.grades = ['七年级', '八年级', '九年级'];
        this.classes = {
            '七年级': ['1班', '2班', '3班', '4班', '5班', '6班', '7班', '8班', '9班', '10班'],
            '八年级': ['1班', '2班', '3班', '4班', '5班', '6班', '7班', '8班', '9班', '10班'],
            '九年级': ['1班', '2班', '3班', '4班', '5班', '6班', '7班', '8班', '9班', '10班']
        };
        this.selectedGrade = '';
        this.selectedClass = '';
        this.changeCallback = null;
    }
    
    /**
     * 渲染选择器界面
     */
    render() {
        const html = `
            <div class="grade-class-selector">
                <h3>请选择您的年级和班级</h3>
                <div class="selector-group">
                    <div class="selector-item">
                        <label for="grade-select">年级：</label>
                        <select id="grade-select">
                            <option value="">请选择年级</option>
                            ${this.grades.map(grade => 
                                `<option value="${grade}">${grade}</option>`
                            ).join('')}
                        </select>
                    </div>
                    <div class="selector-item">
                        <label for="class-select">班级：</label>
                        <select id="class-select" disabled>
                            <option value="">请先选择年级</option>
                        </select>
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
        const gradeSelect = document.getElementById('grade-select');
        const classSelect = document.getElementById('class-select');
        
        gradeSelect.addEventListener('change', (e) => {
            this.selectedGrade = e.target.value;
            this.updateClassOptions();
            this.notifyChange();
        });
        
        classSelect.addEventListener('change', (e) => {
            this.selectedClass = e.target.value;
            this.notifyChange();
        });
    }
    
    /**
     * 更新班级选项
     */
    updateClassOptions() {
        const classSelect = document.getElementById('class-select');
        
        if (this.selectedGrade) {
            classSelect.disabled = false;
            classSelect.innerHTML = `
                <option value="">请选择班级</option>
                ${this.classes[this.selectedGrade].map(cls => 
                    `<option value="${cls}">${cls}</option>`
                ).join('')}
            `;
        } else {
            classSelect.disabled = true;
            classSelect.innerHTML = '<option value="">请先选择年级</option>';
        }
        
        this.selectedClass = '';
    }
    
    /**
     * 获取当前选择结果
     */
    getSelection() {
        return {
            grade: this.selectedGrade,
            class: this.selectedClass,
            isComplete: this.selectedGrade && this.selectedClass
        };
    }
    
    /**
     * 设置选择变化回调函数
     */
    onSelectionChange(callback) {
        this.changeCallback = callback;
    }
    
    /**
     * 通知选择变化
     */
    notifyChange() {
        if (this.changeCallback) {
            this.changeCallback(this.getSelection());
        }
    }
    
    /**
     * 重置选择
     */
    reset() {
        this.selectedGrade = '';
        this.selectedClass = '';
        document.getElementById('grade-select').value = '';
        this.updateClassOptions();
        this.notifyChange();
    }
}