/**
 * Project Celestial - Main Entry Point
 * Three.js scene with Bloom post-processing
 */

import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';

import { ParticleSystem } from './ParticleSystem.js?v=8';
import { PhysicsManager } from './PhysicsManager.js?v=8';
import { WebSocketClient } from './WebSocketClient.js?v=8';

console.log('%c🚀 Project Celestial v8.0 (Shader Fix & Performance) loaded', 'color: #00ff00; font-weight: bold;');

class CelestialApp {
    constructor() {
        this.container = document.getElementById('canvas-container');

        this.scene = null;
        this.camera = null;
        this.renderer = null;
        this.composer = null;

        this.particles = null;
        this.backgroundStars = null; // New Background
        this.physics = null;
        this.wsClient = null;

        this.clock = new THREE.Clock();
        this.currentMode = 'MOD_BOSTA';

        this.wsStatus = document.getElementById('ws-status');
        this.modeDisplay = document.getElementById('current-mode');
        this.coordDisplay = document.getElementById('target-coords');
        this.modeIndicator = document.getElementById('mode-indicator');

        this.init();
    }

    init() {
        this.setupScene();
        this.setupBackground(); // Background setup
        this.setupPostProcessing();
        this.setupParticles();
        this.setupWebSocket();
        this.setupCameraPreview(); // Kamera önizleme
        this.animate();

        window.addEventListener('resize', () => this.onResize());
    }

    setupCameraPreview() {
        const video = document.getElementById('camera-feed');
        const preview = document.getElementById('camera-preview');

        // HTTP'de mediaDevices undefined olabilir
        if (!video || !navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
            console.warn('Kamera API mevcut değil (HTTPS gerekli)');
            if (preview) preview.style.display = 'none';
            return;
        }

        navigator.mediaDevices.getUserMedia({
            video: { width: 640, height: 480, facingMode: 'user' }
        })
            .then(stream => {
                video.srcObject = stream;
                console.log('📷 Kamera önizleme aktif');
            })
            .catch(err => {
                console.warn('Kamera erişimi reddedildi:', err);
                if (preview) preview.style.display = 'none';
            });
    }

    setupScene() {
        this.scene = new THREE.Scene();
        this.scene.fog = new THREE.FogExp2(0x000000, 0.02); // Add depth fog

        this.camera = new THREE.PerspectiveCamera(
            60,
            window.innerWidth / window.innerHeight,
            0.1,
            1000
        );
        this.camera.position.z = 20; // Slightly further back

        this.renderer = new THREE.WebGLRenderer({
            antialias: false, // Performance optimization for post-processing
            powerPreference: "high-performance"
        });
        this.renderer.setSize(window.innerWidth, window.innerHeight);
        this.renderer.setPixelRatio(Math.min(window.devicePixelRatio, 1.5)); // Limit pixel ratio
        this.container.appendChild(this.renderer.domElement);
    }

    setupBackground() {
        // Create static starfield background
        const geometry = new THREE.BufferGeometry();
        const count = 2000;
        const positions = new Float32Array(count * 3);
        const sizes = new Float32Array(count);

        for (let i = 0; i < count; i++) {
            positions[i * 3] = (Math.random() - 0.5) * 100;
            positions[i * 3 + 1] = (Math.random() - 0.5) * 100;
            positions[i * 3 + 2] = (Math.random() - 0.5) * 50 - 20; // Push back
            sizes[i] = Math.random() * 1.5; // Small stars
        }

        geometry.setAttribute('position', new THREE.BufferAttribute(positions, 3));
        geometry.setAttribute('size', new THREE.BufferAttribute(sizes, 1));

        const material = new THREE.PointsMaterial({
            color: 0xffffff,
            size: 0.1,
            sizeAttenuation: true,
            transparent: true,
            opacity: 0.8
        });

        this.backgroundStars = new THREE.Points(geometry, material);
        this.scene.add(this.backgroundStars);
    }

    setupPostProcessing() {
        this.composer = new EffectComposer(this.renderer);

        const renderPass = new RenderPass(this.scene, this.camera);
        this.composer.addPass(renderPass);

        // TRAIL GLOW - dengeli neon effect
        const bloomPass = new UnrealBloomPass(
            new THREE.Vector2(window.innerWidth, window.innerHeight),
            1.3,    // strength - dengeli (2.0 -> 1.3)
            0.8,    // radius
            0.1     // threshold
        );
        this.composer.addPass(bloomPass);
    }

    setupParticles() {
        this.physics = new PhysicsManager();
        this.particles = new ParticleSystem(this.scene, 2000); // Trail particles
    }

    setupWebSocket() {
        this.wsClient = new WebSocketClient('ws://localhost:8000/ws');

        this.wsClient.onConnect(() => {
            this.wsStatus.classList.add('connected');
            this.wsStatus.querySelector('.text').textContent = 'Bağlandı';
        });

        this.wsClient.onDisconnect(() => {
            this.wsStatus.classList.remove('connected');
            this.wsStatus.querySelector('.text').textContent = 'Bağlantı kesildi';
        });

        this.wsClient.onData((data) => {
            this.handleData(data);
        });

        this.wsClient.connect();
    }

    handleData(data) {
        // Debug log (kaldırılabilir)
        // console.log('WS Data:', data.gesture_mode, data.is_detected);

        if (data.is_detected && data.target_point) {
            this.particles.setTarget(data.target_point.x, data.target_point.y);

            // Mod değişikliğini SADECE el algılandığında işle
            // BOSTA gelse bile, eğer el hala görülüyorsa son aktif modu koru
            if (data.gesture_mode &&
                data.gesture_mode !== 'MOD_BOSTA' &&
                data.gesture_mode !== this.currentMode) {
                this.currentMode = data.gesture_mode;
                this.physics.setMode(this.currentMode);
                this.updateModeUI();
            }

            // UI güncelle
            if (Math.random() > 0.9) {
                this.coordDisplay.textContent =
                    `${data.target_point.x.toFixed(2)}, ${data.target_point.y.toFixed(2)}`;
            }
        } else {
            // El kayboldu - belirli bir süre sonra BOSTA'ya dön
            // Frontend tarafında da debounce uygula
            if (!this.lostTimeout) {
                this.lostTimeout = setTimeout(() => {
                    this.currentMode = 'MOD_BOSTA';
                    this.physics.setMode('MOD_BOSTA');
                    this.updateModeUI();
                    this.lostTimeout = null;
                }, 500); // 500ms sonra BOSTA
            }
        }

        // El geri gelince timeout'u iptal et
        if (data.is_detected && this.lostTimeout) {
            clearTimeout(this.lostTimeout);
            this.lostTimeout = null;
        }
    }

    updateModeUI() {
        const modeName = this.currentMode.replace('MOD_', '');
        this.modeDisplay.textContent = modeName;

        this.modeIndicator.textContent = modeName;
        this.modeIndicator.className = 'visible mod-' + modeName.toLowerCase();

        clearTimeout(this.modeTimeout);
        this.modeTimeout = setTimeout(() => {
            this.modeIndicator.classList.remove('visible');
        }, 2000);
    }

    animate() {
        requestAnimationFrame(() => this.animate());

        const deltaTime = this.clock.getDelta();

        this.physics.update();
        this.particles.update(this.physics, deltaTime);

        // Slow background rotation
        if (this.backgroundStars) {
            this.backgroundStars.rotation.z += 0.0002;
        }

        this.composer.render();
    }

    onResize() {
        const width = window.innerWidth;
        const height = window.innerHeight;

        this.camera.aspect = width / height;
        this.camera.updateProjectionMatrix();

        this.renderer.setSize(width, height);
        this.composer.setSize(width, height);
    }
}

document.addEventListener('DOMContentLoaded', () => {
    window.celestialApp = new CelestialApp();
});
