/**
 * WebSocket Client for Project Celestial
 * Handles connection to Python backend
 */

export class WebSocketClient {
    constructor(url = 'ws://localhost:8000/ws') {
        this.url = url;
        this.ws = null;
        this.isConnected = false;
        this.reconnectAttempts = 0;
        this.maxReconnectAttempts = 10;
        this.reconnectDelay = 2000;
        
        this.onDataCallback = null;
        this.onConnectCallback = null;
        this.onDisconnectCallback = null;
    }
    
    connect() {
        try {
            this.ws = new WebSocket(this.url);
            
            this.ws.onopen = () => {
                console.log('✅ WebSocket bağlandı');
                this.isConnected = true;
                this.reconnectAttempts = 0;
                if (this.onConnectCallback) this.onConnectCallback();
            };
            
            this.ws.onclose = () => {
                console.log('🔌 WebSocket kapandı');
                this.isConnected = false;
                if (this.onDisconnectCallback) this.onDisconnectCallback();
                this.tryReconnect();
            };
            
            this.ws.onerror = (error) => {
                console.error('❌ WebSocket hatası:', error);
            };
            
            this.ws.onmessage = (event) => {
                try {
                    const data = JSON.parse(event.data);
                    if (this.onDataCallback) {
                        this.onDataCallback(data);
                    }
                } catch (e) {
                    console.error('JSON parse hatası:', e);
                }
            };
        } catch (error) {
            console.error('WebSocket bağlantı hatası:', error);
            this.tryReconnect();
        }
    }
    
    tryReconnect() {
        if (this.reconnectAttempts < this.maxReconnectAttempts) {
            this.reconnectAttempts++;
            console.log(`🔄 Yeniden bağlanılıyor... (${this.reconnectAttempts}/${this.maxReconnectAttempts})`);
            setTimeout(() => this.connect(), this.reconnectDelay);
        }
    }
    
    onData(callback) {
        this.onDataCallback = callback;
    }
    
    onConnect(callback) {
        this.onConnectCallback = callback;
    }
    
    onDisconnect(callback) {
        this.onDisconnectCallback = callback;
    }
    
    disconnect() {
        if (this.ws) {
            this.ws.close();
        }
    }
}
