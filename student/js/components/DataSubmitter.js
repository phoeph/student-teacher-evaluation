/**
 * 数据提交器组件
 * 负责处理评价数据的网络提交和本地备份
 */
class DataSubmitter {
    constructor(serverUrl = null) {
        // 自动检测服务器地址，或使用默认配置
        this.serverUrl = serverUrl || this.detectServerUrl();
        console.log('数据提交器初始化，服务器地址:', this.serverUrl);
        this.retryCount = 3;
        this.retryDelay = 1000;
        this.isSubmitting = false;
    }
    
    /**
     * 提交评价数据
     */
    async submitData(evaluationData) {
        if (this.isSubmitting) {
            throw new Error('正在提交中，请稍候...');
        }
        
        // 首次提交时确认服务器地址
        if (!localStorage.getItem('serverUrlConfirmed')) {
            const confirmed = await this.confirmServerUrl(true);
            if (!confirmed) {
                throw new Error('请先配置正确的服务器地址');
            }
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
     * 确认服务器地址（可强制显示）
     */
    async confirmServerUrl(forceShow = false) {
        // 如果不是强制显示，且已经配置过，则直接返回true
        if (!forceShow && localStorage.getItem('serverUrlConfirmed')) {
            return true;
        }
        
        return new Promise((resolve) => {
            const modal = document.createElement('div');
            modal.className = 'modal';
            modal.style.display = 'block';
            
            modal.innerHTML = `
                <div class="modal-content">
                    <div class="modal-header">
                        <h3 class="modal-title">配置服务器地址</h3>
                    </div>
                    <div class="modal-body">
                        <p>请输入管理员端的服务器地址：</p>
                        <input type="text" id="serverUrlInput" value="${this.serverUrl}" 
                               style="width: 100%; padding: 10px; margin: 10px 0; border: 2px solid #ddd; border-radius: 6px; font-size: 16px;">
                        <div style="margin: 15px 0; padding: 12px; background: #f8f9fa; border-radius: 6px; border-left: 4px solid #3498db;">
                            <p style="font-size: 14px; color: #2c3e50; margin: 0;">
                                <strong>📋 获取服务器地址步骤：</strong><br>
                                1. 管理员电脑启动管理端程序<br>
                                2. 启动"数据接收服务"<br>
                                3. 复制显示的地址（如：http://192.168.1.50:18888）
                            </p>
                        </div>
                        <div style="margin: 10px 0;">
                            <button id="testConnectionBtn" style="padding: 8px 16px; background: #28a745; color: white; border: none; border-radius: 4px; cursor: pointer; margin-right: 10px;">测试连接</button>
                            <span id="connectionStatus" style="font-size: 14px; color: #666;"></span>
                        </div>
                    </div>
                    <div class="modal-footer" style="text-align: right; margin-top: 20px;">
                        <button id="cancelBtn" style="margin-right: 10px; padding: 10px 20px; border: 1px solid #ddd; background: white; border-radius: 4px; cursor: pointer;">取消</button>
                        <button id="confirmBtn" style="padding: 10px 20px; background: #3498db; color: white; border: none; border-radius: 4px; cursor: pointer; font-weight: bold;">确认保存</button>
                    </div>
                </div>
            `;
            
            document.body.appendChild(modal);
            
            const input = modal.querySelector('#serverUrlInput');
            const confirmBtn = modal.querySelector('#confirmBtn');
            const cancelBtn = modal.querySelector('#cancelBtn');
            const testBtn = modal.querySelector('#testConnectionBtn');
            const statusSpan = modal.querySelector('#connectionStatus');
            
            input.focus();
            input.select();
            
            // 测试连接功能
            testBtn.onclick = async () => {
                const url = input.value.trim();
                if (!url) {
                    statusSpan.textContent = '❌ 请先输入服务器地址';
                    statusSpan.style.color = '#e74c3c';
                    return;
                }
                
                statusSpan.textContent = '🔄 正在测试连接...';
                statusSpan.style.color = '#f39c12';
                testBtn.disabled = true;
                
                try {
                    const response = await fetch(url + '/ping', {
                        method: 'GET',
                        timeout: 5000
                    });
                    
                    if (response.ok) {
                        statusSpan.textContent = '✅ 连接成功！';
                        statusSpan.style.color = '#27ae60';
                    } else {
                        statusSpan.textContent = '❌ 服务器响应异常';
                        statusSpan.style.color = '#e74c3c';
                    }
                } catch (error) {
                    statusSpan.textContent = '❌ 无法连接到服务器';
                    statusSpan.style.color = '#e74c3c';
                } finally {
                    testBtn.disabled = false;
                }
            };
            
            confirmBtn.onclick = () => {
                const url = input.value.trim();
                if (url) {
                    this.setServerUrl(url);
                    localStorage.setItem('serverUrlConfirmed', 'true');
                    document.body.removeChild(modal);
                    resolve(true);
                } else {
                    alert('请输入有效的服务器地址');
                }
            };
            
            cancelBtn.onclick = () => {
                document.body.removeChild(modal);
                resolve(false);
            };
            
            // 按Enter确认
            input.onkeypress = (e) => {
                if (e.key === 'Enter') {
                    confirmBtn.click();
                }
            };
            
            // 点击背景关闭
            modal.onclick = (e) => {
                if (e.target === modal) {
                    cancelBtn.click();
                }
            };
        });
    }
    
    /**
     * 尝试提交数据（带重试机制）
     */
    async attemptSubmission(data, attempt = 1) {
        try {
            const response = await fetch(this.serverUrl + '/submit', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    timestamp: new Date().toISOString(),
                    ...data
                }),
                timeout: 10000 // 10秒超时
            });
            
            if (!response.ok) {
                throw new Error(`HTTP ${response.status}: ${response.statusText}`);
            }
            
            const result = await response.json();
            return {
                success: true,
                message: '评价提交成功！',
                data: result
            };
            
        } catch (error) {
            console.error(`提交尝试 ${attempt} 失败:`, error);
            
            if (attempt < this.retryCount) {
                // 等待后重试
                await this.delay(this.retryDelay * attempt);
                return this.attemptSubmission(data, attempt + 1);
            } else {
                throw new Error(`网络连接失败，已重试 ${this.retryCount} 次`);
            }
        }
    }
    
    /**
     * 延迟函数
     */
    delay(ms) {
        return new Promise(resolve => setTimeout(resolve, ms));
    }
    
    /**
     * 保存数据到本地存储
     */
    saveToLocal(data) {
        try {
            const timestamp = new Date().toISOString();
            const localData = {
                timestamp,
                ...data,
                status: 'pending' // 标记为待发送
            };
            
            // 保存到 localStorage
            const existingData = JSON.parse(localStorage.getItem('pendingEvaluations') || '[]');
            existingData.push(localData);
            localStorage.setItem('pendingEvaluations', JSON.stringify(existingData));
            
            // 同时提供文件下载
            this.downloadBackup(localData);
            
            return {
                success: true,
                message: '数据已保存到本地，网络恢复后将自动重新提交',
                isLocal: true
            };
            
        } catch (error) {
            console.error('本地保存失败:', error);
            throw new Error('数据保存失败，请联系管理员');
        }
    }
    
    /**
     * 下载备份文件
     */
    downloadBackup(data) {
        try {
            const timestamp = new Date().toISOString().replace(/[:.]/g, '-');
            const filename = `evaluation-backup-${timestamp}.json`;
            
            const blob = new Blob([JSON.stringify(data, null, 2)], {
                type: 'application/json'
            });
            
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = filename;
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
            URL.revokeObjectURL(url);
            
        } catch (error) {
            console.error('文件下载失败:', error);
        }
    }
    
    /**
     * 检查网络连接状态
     */
    async checkConnection() {
        try {
            const response = await fetch(this.serverUrl + '/ping', {
                method: 'GET',
                timeout: 5000
            });
            return response.ok;
        } catch (error) {
            return false;
        }
    }
    
    /**
     * 重新发送本地保存的数据
     */
    async resendPendingData() {
        const pendingData = JSON.parse(localStorage.getItem('pendingEvaluations') || '[]');
        
        if (pendingData.length === 0) {
            return { success: true, message: '没有待发送的数据' };
        }
        
        const results = [];
        
        for (let i = 0; i < pendingData.length; i++) {
            const data = pendingData[i];
            
            try {
                await this.attemptSubmission(data);
                results.push({ index: i, success: true });
            } catch (error) {
                results.push({ index: i, success: false, error: error.message });
            }
        }
        
        // 移除成功发送的数据
        const successIndices = results.filter(r => r.success).map(r => r.index);
        const remainingData = pendingData.filter((_, index) => !successIndices.includes(index));
        localStorage.setItem('pendingEvaluations', JSON.stringify(remainingData));
        
        return {
            success: true,
            message: `成功发送 ${successIndices.length} 条数据，剩余 ${remainingData.length} 条`,
            results
        };
    }
    
    /**
     * 启动网络状态监控
     */
    startNetworkMonitoring() {
        // 监听网络状态变化
        window.addEventListener('online', () => {
            console.log('网络已恢复，尝试重新发送数据...');
            this.handleNetworkRestore();
        });
        
        window.addEventListener('offline', () => {
            console.log('网络连接断开');
        });
        
        // 定期检查网络状态和重发数据
        setInterval(() => {
            if (navigator.onLine && this.getPendingCount() > 0) {
                this.handleNetworkRestore();
            }
        }, 30000); // 每30秒检查一次
    }
    
    /**
     * 处理网络恢复
     */
    async handleNetworkRestore() {
        try {
            const isConnected = await this.checkConnection();
            if (isConnected) {
                const result = await this.resendPendingData();
                if (result.results && result.results.some(r => r.success)) {
                    console.log('自动重发成功:', result.message);
                }
            }
        } catch (error) {
            console.error('自动重发失败:', error);
        }
    }
    
    /**
     * 获取待发送数据数量
     */
    getPendingCount() {
        const pendingData = JSON.parse(localStorage.getItem('pendingEvaluations') || '[]');
        return pendingData.length;
    }
    
    /**
     * 清空本地数据
     */
    clearLocalData() {
        localStorage.removeItem('pendingEvaluations');
    }
    
    /**
     * 自动检测服务器地址
     */
    detectServerUrl() {
        // 尝试从当前页面的主机获取IP
        const currentHost = window.location.hostname;
        
        // 如果是本地文件，尝试获取本机IP
        if (currentHost === '' || currentHost === 'localhost' || currentHost === '127.0.0.1') {
            // 提示用户输入服务器地址
            const savedUrl = localStorage.getItem('serverUrl');
            if (savedUrl) {
                console.log('使用已保存的服务器地址:', savedUrl);
                return savedUrl;
            }
            
            // 使用默认地址，但会在首次提交时提示用户确认
            return 'http://192.168.1.100:18888';
        } else {
            // 使用当前主机的IP和默认端口
            return `http://${currentHost}:18888`;
        }
    }

    /**
     * 设置服务器地址
     */
    setServerUrl(url) {
        this.serverUrl = url;
        localStorage.setItem('serverUrl', url);
        console.log('服务器地址已更新:', url);
    }
    
    /**
     * 获取当前服务器地址
     */
    getServerUrl() {
        return this.serverUrl;
    }
}