/**
 * Web版数据提交器组件
 * 自动使用当前页面的服务器地址，无需手动配置
 */
class WebDataSubmitter {
    constructor() {
        // 自动使用当前页面的服务器地址
        this.serverUrl = this.getCurrentServerUrl();
        console.log('Web数据提交器初始化，服务器地址:', this.serverUrl);
        this.retryCount = 3;
        this.retryDelay = 1000;
        this.isSubmitting = false;
    }
    
    /**
     * 获取当前页面的服务器地址
     */
    getCurrentServerUrl() {
        const protocol = window.location.protocol;
        const hostname = window.location.hostname;
        const port = window.location.port;
        
        if (port) {
            return `${protocol}//${hostname}:${port}`;
        } else {
            return `${protocol}//${hostname}`;
        }
    }
    
    /**
     * 提交评价数据
     */
    async submitData(evaluationData) {
        if (this.isSubmitting) {
            throw new Error('正在提交中，请稍候...');
        }
        
        this.isSubmitting = true;
        
        try {
            const result = await this.attemptSubmission(evaluationData);
            this.isSubmitting = false;
            return result;
        } catch (error) {
            this.isSubmitting = false;
            
            // 网络失败时提供本地保存选项
            console.error('数据提交失败:', error);
            this.saveToLocal(evaluationData);
            throw error;
        }
    }
    
    /**
     * 显示感谢页面并自动刷新
     */
    showThankYouPage(result) {
        // 创建感谢页面覆盖层
        const overlay = document.createElement('div');
        overlay.style.cssText = `
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: rgba(0, 0, 0, 0.8);
            z-index: 10000;
            display: flex;
            justify-content: center;
            align-items: center;
        `;
        
        const thankYouBox = document.createElement('div');
        thankYouBox.style.cssText = `
            background: white;
            padding: 40px;
            border-radius: 15px;
            text-align: center;
            max-width: 500px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.3);
            animation: fadeInScale 0.5s ease-out;
        `;
        
        // 添加动画样式
        const style = document.createElement('style');
        style.textContent = `
            @keyframes fadeInScale {
                from {
                    opacity: 0;
                    transform: scale(0.8);
                }
                to {
                    opacity: 1;
                    transform: scale(1);
                }
            }
            
            .countdown {
                font-size: 18px;
                color: #3498db;
                font-weight: bold;
                margin-top: 20px;
            }
        `;
        document.head.appendChild(style);
        
        let countdown = 10;
        
        thankYouBox.innerHTML = `
            <div style="font-size: 48px; color: #27ae60; margin-bottom: 20px;">✅</div>
            <h2 style="color: #2c3e50; margin-bottom: 15px;">评价提交成功！</h2>
            <p style="color: #7f8c8d; font-size: 16px; line-height: 1.6;">
                ${result.message}<br>
                这是第 <strong>${result.receivedCount}</strong> 份提交的评价
            </p>
            <div style="margin: 30px 0; padding: 20px; background: #ecf0f1; border-radius: 8px;">
                <p style="color: #2c3e50; margin: 0; font-size: 18px;">
                    🎉 感谢您的认真评价！
                </p>
                <p style="color: #7f8c8d; margin: 10px 0 0 0; font-size: 14px;">
                    您的评价对改善教学质量非常重要
                </p>
            </div>
            <div class="countdown">
                页面将在 <span id="countdown-number">${countdown}</span> 秒后自动刷新
            </div>
        `;
        
        overlay.appendChild(thankYouBox);
        document.body.appendChild(overlay);
        
        // 倒计时
        const countdownElement = document.getElementById('countdown-number');
        const countdownInterval = setInterval(() => {
            countdown--;
            if (countdownElement) {
                countdownElement.textContent = countdown;
            }
            
            if (countdown <= 0) {
                clearInterval(countdownInterval);
                // 刷新页面
                window.location.reload();
            }
        }, 1000);
        
        // 点击任意地方也可以立即刷新
        overlay.addEventListener('click', () => {
            clearInterval(countdownInterval);
            window.location.reload();
        });
    }
    
    /**
     * 尝试提交数据（带重试机制）
     */
    async attemptSubmission(data) {
        let lastError;
        
        for (let attempt = 1; attempt <= this.retryCount; attempt++) {
            try {
                console.log(`尝试提交数据 (第${attempt}次)...`);
                
                const response = await fetch(`${this.serverUrl}/api/submit`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify(data)
                });
                
                if (!response.ok) {
                    const errorData = await response.json().catch(() => ({}));
                    throw new Error(errorData.error || `HTTP ${response.status}: ${response.statusText}`);
                }
                
                const result = await response.json();
                console.log('数据提交成功:', result);
                
                return {
                    success: true,
                    message: result.message || '评价提交成功',
                    receivedCount: result.received_count
                };
                
            } catch (error) {
                lastError = error;
                console.warn(`第${attempt}次提交失败:`, error.message);
                
                if (attempt < this.retryCount) {
                    console.log(`等待${this.retryDelay}ms后重试...`);
                    await this.delay(this.retryDelay);
                    this.retryDelay *= 2; // 指数退避
                }
            }
        }
        
        throw new Error(`提交失败 (已重试${this.retryCount}次): ${lastError.message}`);
    }
    
    /**
     * 检查服务器连接状态
     */
    async checkConnection() {
        try {
            const response = await fetch(`${this.serverUrl}/api/ping`, {
                method: 'GET',
                timeout: 5000
            });
            
            if (response.ok) {
                const data = await response.json();
                return {
                    success: true,
                    message: '连接正常',
                    receivedCount: data.received_count
                };
            } else {
                return {
                    success: false,
                    message: `服务器响应错误: ${response.status}`
                };
            }
        } catch (error) {
            return {
                success: false,
                message: `连接失败: ${error.message}`
            };
        }
    }
    
    /**
     * 保存数据到本地存储（备份）
     */
    saveToLocal(data) {
        try {
            const timestamp = new Date().toISOString().replace(/[:.]/g, '-');
            const key = `evaluation-backup-${timestamp}`;
            
            const backupData = {
                ...data,
                backupTime: new Date().toISOString(),
                backupReason: '网络提交失败，自动本地备份'
            };
            
            localStorage.setItem(key, JSON.stringify(backupData));
            console.log('数据已保存到本地备份:', key);
            
            // 显示备份提示
            this.showBackupNotification(key);
            
        } catch (error) {
            console.error('本地备份失败:', error);
        }
    }
    
    /**
     * 显示备份通知
     */
    showBackupNotification(backupKey) {
        const notification = document.createElement('div');
        notification.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            background: #f39c12;
            color: white;
            padding: 15px 20px;
            border-radius: 6px;
            box-shadow: 0 4px 8px rgba(0,0,0,0.2);
            z-index: 10000;
            max-width: 300px;
            font-size: 14px;
        `;
        
        notification.innerHTML = `
            <strong>⚠️ 网络提交失败</strong><br>
            数据已自动保存到本地备份<br>
            <small>备份ID: ${backupKey.split('-').pop()}</small>
        `;
        
        document.body.appendChild(notification);
        
        // 5秒后自动移除
        setTimeout(() => {
            if (notification.parentNode) {
                notification.parentNode.removeChild(notification);
            }
        }, 5000);
    }
    
    /**
     * 获取本地备份列表
     */
    getLocalBackups() {
        const backups = [];
        
        for (let i = 0; i < localStorage.length; i++) {
            const key = localStorage.key(i);
            if (key && key.startsWith('evaluation-backup-')) {
                try {
                    const data = JSON.parse(localStorage.getItem(key));
                    backups.push({
                        key: key,
                        timestamp: data.backupTime,
                        grade: data.grade,
                        class: data.class,
                        reason: data.backupReason
                    });
                } catch (error) {
                    console.warn('解析备份数据失败:', key, error);
                }
            }
        }
        
        return backups.sort((a, b) => new Date(b.timestamp) - new Date(a.timestamp));
    }
    
    /**
     * 清理本地备份
     */
    clearLocalBackups() {
        const keys = [];
        for (let i = 0; i < localStorage.length; i++) {
            const key = localStorage.key(i);
            if (key && key.startsWith('evaluation-backup-')) {
                keys.push(key);
            }
        }
        
        keys.forEach(key => localStorage.removeItem(key));
        console.log(`已清理 ${keys.length} 个本地备份`);
        
        return keys.length;
    }
    
    /**
     * 延迟函数
     */
    delay(ms) {
        return new Promise(resolve => setTimeout(resolve, ms));
    }
    
    /**
     * 获取服务器地址（兼容性方法）
     */
    getServerUrl() {
        return this.serverUrl;
    }
    
    /**
     * 确认服务器地址（兼容性方法，Web版本不需要配置）
     */
    async confirmServerUrl() {
        // Web版本自动使用当前服务器地址，无需确认
        return true;
    }
}