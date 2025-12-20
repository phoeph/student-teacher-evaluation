/**
 * 学生端服务器地址批量配置助手
 * 用于机房批量部署时预设服务器地址
 */

// 方法1：通过JavaScript预设服务器地址
function presetServerUrl(serverUrl) {
    localStorage.setItem('serverUrl', serverUrl);
    localStorage.setItem('serverUrlConfirmed', 'true');
    console.log('服务器地址已预设:', serverUrl);
}

// 方法2：检测并设置服务器地址
function autoDetectAndSetServer() {
    // 常见的服务器地址模式
    const commonAddresses = [
        'http://192.168.1.1:18888',
        'http://192.168.1.100:18888',
        'http://192.168.0.1:18888',
        'http://192.168.0.100:18888',
        'http://10.0.0.1:18888',
        'http://172.16.0.1:18888'
    ];
    
    // 尝试ping每个地址
    commonAddresses.forEach(async (url) => {
        try {
            const response = await fetch(url + '/ping', { 
                method: 'GET', 
                timeout: 2000 
            });
            if (response.ok) {
                presetServerUrl(url);
                alert(`自动检测到服务器地址: ${url}`);
                return;
            }
        } catch (error) {
            // 继续尝试下一个地址
        }
    });
}

// 方法3：从URL参数获取服务器地址
function getServerFromUrl() {
    const urlParams = new URLSearchParams(window.location.search);
    const serverUrl = urlParams.get('server');
    
    if (serverUrl) {
        presetServerUrl(serverUrl);
        console.log('从URL参数获取服务器地址:', serverUrl);
    }
}

// 使用示例：
// 1. 直接设置：presetServerUrl('http://192.168.1.50:18888');
// 2. 自动检测：autoDetectAndSetServer();
// 3. URL参数：student/index.html?server=http://192.168.1.50:18888