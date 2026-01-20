/**
 * Trail Particle System for Project Celestial
 * Each particle is a line with trail history
 * Like the reference video - individual glowing trails forming a sphere
 */

import * as THREE from 'three';

export class ParticleSystem {
    constructor(scene, count = 2000) { // Fewer particles with trails
        this.scene = scene;
        this.count = count;
        this.trailLength = 20; // LIFSI YAPI: Kuyruk boyu uzatıldı (8 -> 20)

        // Current positions
        this.positions = [];
        this.velocities = [];
        this.colors = [];

        // Trail history for each particle
        this.trails = [];

        this.target = { x: 0, y: 0, z: 0 };
        this.sceneWidth = 30;
        this.sceneHeight = 20;

        this.init();
    }

    init() {
        // Initialize particles with trail history
        for (let i = 0; i < this.count; i++) {
            // Sphere distribution with spiral pattern
            const phi = Math.acos(-1 + (2 * i) / this.count);
            const theta = Math.sqrt(this.count * Math.PI) * phi;
            const radius = 5 + Math.random() * 2;

            const x = radius * Math.cos(theta) * Math.sin(phi);
            const y = radius * Math.sin(theta) * Math.sin(phi);
            const z = radius * Math.cos(phi);

            this.positions.push(new THREE.Vector3(x, y, z));
            this.velocities.push(new THREE.Vector3(0, 0, 0));

            // Random color in cyan-green-yellow range
            const hue = 0.1 + Math.random() * 0.4; // 0.1-0.5 = yellow to cyan
            const color = new THREE.Color().setHSL(hue, 1.0, 0.5);
            this.colors.push(color);

            // Initialize trail with same position
            const trail = [];
            for (let j = 0; j < this.trailLength; j++) {
                trail.push(new THREE.Vector3(x, y, z));
            }
            this.trails.push(trail);
        }

        // Create line geometry for all trails
        this.createTrailGeometry();
    }

    createTrailGeometry() {
        // Total vertices = particles * trailLength
        const vertexCount = this.count * this.trailLength;

        const positions = new Float32Array(vertexCount * 3);
        const colors = new Float32Array(vertexCount * 3);
        const alphas = new Float32Array(vertexCount);

        // Initialize positions and colors
        for (let i = 0; i < this.count; i++) {
            const color = this.colors[i];

            for (let j = 0; j < this.trailLength; j++) {
                const idx = (i * this.trailLength + j) * 3;
                const trail = this.trails[i][j];

                positions[idx] = trail.x;
                positions[idx + 1] = trail.y;
                positions[idx + 2] = trail.z;

                colors[idx] = color.r;
                colors[idx + 1] = color.g;
                colors[idx + 2] = color.b;

                // Alpha fades along trail
                alphas[i * this.trailLength + j] = 1.0 - (j / this.trailLength);
            }
        }

        this.geometry = new THREE.BufferGeometry();
        this.geometry.setAttribute('position', new THREE.BufferAttribute(positions, 3));
        this.geometry.setAttribute('color', new THREE.BufferAttribute(colors, 3));
        this.geometry.setAttribute('alpha', new THREE.BufferAttribute(alphas, 1));

        // Create indices for line segments
        const indices = [];
        for (let i = 0; i < this.count; i++) {
            const base = i * this.trailLength;
            for (let j = 0; j < this.trailLength - 1; j++) {
                indices.push(base + j, base + j + 1);
            }
        }
        this.geometry.setIndex(indices);

        this.material = new THREE.ShaderMaterial({
            uniforms: {
                uGlow: { value: 1.0 }
            },
            vertexShader: this.vertexShader(),
            fragmentShader: this.fragmentShader(),
            transparent: true,
            blending: THREE.AdditiveBlending,
            depthWrite: false,
            vertexColors: true
        });

        this.lines = new THREE.LineSegments(this.geometry, this.material);
        this.scene.add(this.lines);
    }

    vertexShader() {
        return `
            attribute float alpha;
            varying vec3 vColor;
            varying float vAlpha;
            
            void main() {
                vColor = color;
                vAlpha = alpha;
                
                vec4 mvPosition = modelViewMatrix * vec4(position, 1.0);
                gl_Position = projectionMatrix * mvPosition;
            }
        `;
    }

    fragmentShader() {
        return `
            varying vec3 vColor;
            varying float vAlpha;
            uniform float uGlow;
            
            void main() {
                // Mod bazlı parlaklık kontrolü (uGlow)
                vec3 glowColor = vColor * uGlow; 
                float finalAlpha = pow(vAlpha, 1.5) * 0.9;
                gl_FragColor = vec4(glowColor, finalAlpha);
            }
        `;
    }

    mapCoordinates(x, y) {
        return {
            x: (x - 0.5) * this.sceneWidth,
            y: -(y - 0.5) * this.sceneHeight
        };
    }

    setTarget(x, y) {
        const mapped = this.mapCoordinates(x, y);
        this.target.x = mapped.x;
        this.target.y = mapped.y;
    }

    getSplitTargets(splitCount) {
        const targets = [];
        const radius = 4; // Gruplar arası mesafe
        for (let i = 0; i < splitCount; i++) {
            const angle = (i / splitCount) * Math.PI * 2 - Math.PI / 2;
            // ELİ TAKİP ET: Target noktalarını mevcut el konumuna (this.target) göre hesapla
            targets.push({
                x: this.target.x + Math.cos(angle) * radius,
                y: this.target.y + Math.sin(angle) * radius,
                z: this.target.z || 0
            });
        }
        return targets;
    }

    update(physics, deltaTime) {
        const phys = physics.getPhysics();
        const targetColor = physics.getColor();

        // Update glow uniform
        this.material.uniforms.uGlow.value = phys.glow;

        const splitTargets = phys.splitTargets > 1
            ? this.getSplitTargets(phys.splitTargets)
            : [this.target];

        const positionAttr = this.geometry.attributes.position.array;
        const colorAttr = this.geometry.attributes.color.array;

        for (let i = 0; i < this.count; i++) {
            const pos = this.positions[i];
            const vel = this.velocities[i];
            const trail = this.trails[i];

            // Get target for this particle
            let activeTarget;
            if (phys.splitTargets > 1) {
                const targetIndex = i % phys.splitTargets;
                activeTarget = splitTargets[targetIndex];
            } else {
                activeTarget = this.target;
            }

            // Calculate force
            const dx = activeTarget.x - pos.x;
            const dy = activeTarget.y - pos.y;
            const dz = (activeTarget.z || 0) - pos.z;
            const dist = Math.sqrt(dx * dx + dy * dy + dz * dz);

            let force = phys.attraction;

            // --- GECİKMELİ TAKİP (Lagging Effect) ---
            // Her parçacık için çekim gücünü hafifçe değiştirerek "kuyruk" oluştur
            if (phys.attraction > 0) {
                const lagFactor = 0.5 + (i / this.count) * 0.5; // %50 ile %100 arası güç
                force *= lagFactor;
            }

            // --- 1. BOŞTA SÜZÜLME (Idle Drift) ---
            if (force === 0) {
                // Rastgele ama yumuşak sürüklenme (Perlin noise benzeri basit drift)
                const time = Date.now() * 0.0005;
                vel.x += Math.sin(time + i * 0.1) * 0.002;
                vel.y += Math.cos(time + i * 0.15) * 0.002;
                vel.z += Math.sin(time * 0.8 + i) * 0.002;
            }

            // --- 2. GÜÇLÜ İTME (Fibrous Organization) ---
            const minR = phys.minRadius || 2;
            if (dist < minR && force > 0) {
                const repulsionFactor = Math.pow(1 - dist / minR, 2);
                force = -0.8 * repulsionFactor;

                // Spiral yörüngeye zorla
                const tangX = -(pos.y - activeTarget.y);
                const tangY = (pos.x - activeTarget.x);
                vel.x += tangX * 0.015;
                vel.y += tangY * 0.015;
            }

            // Patlama modu
            if (phys.repulsion && dist < 20) {
                force = -phys.repulsionForce * (1 - dist / 20);
            }

            if (dist > 0.01 && force !== 0) {
                vel.x += (dx / dist) * force;
                vel.y += (dy / dist) * force;
                vel.z += (dz / dist) * force * 0.5;
            }

            // Rotation (Girdap etkisi)
            if (phys.rotation > 0) {
                const sin = Math.sin(phys.rotation);
                // Orbit hızı
                vel.x += (-(pos.y - activeTarget.y) * sin) * 0.15;
                vel.y += ((pos.x - activeTarget.x) * sin) * 0.15;
            }

            // Spread noise (Liflerin ayrışması için çok önemli!)
            // Liflerin birbirine yapışmasını önlemek için rastgele itme
            const noiseScale = phys.spread * 0.3;
            vel.x += (Math.random() - 0.5) * noiseScale;
            vel.y += (Math.random() - 0.5) * noiseScale;
            vel.z += (Math.random() - 0.5) * noiseScale;

            // Friction (Sürtünme - Akışkanlık hissi için)
            const friction = phys.friction || 0.95;
            vel.x *= friction;
            vel.y *= friction;
            vel.z *= friction;

            // Update position
            pos.x += vel.x;
            pos.y += vel.y;
            pos.z += vel.z;

            // KÜRESEL SINIR KONTROLÜ (Dikdörtgen yerine Küre)
            // Girdabın "kutuya" çarpıp şekil bozmasını engeller
            const maxRadius = 40.0;
            const distFromCenter = Math.sqrt(pos.x * pos.x + pos.y * pos.y + pos.z * pos.z);
            if (distFromCenter > maxRadius) {
                const ratio = maxRadius / distFromCenter;
                pos.x *= ratio;
                pos.y *= ratio;
                pos.z *= ratio;
                vel.multiplyScalar(-0.2); // Sınıra çarpınca hız kaybet
            }

            // Update trail
            for (let j = this.trailLength - 1; j > 0; j--) {
                trail[j].copy(trail[j - 1]);
            }
            trail[0].copy(pos);

            // Update geometry
            for (let j = 0; j < this.trailLength; j++) {
                const idx = (i * this.trailLength + j) * 3;
                positionAttr[idx] = trail[j].x;
                positionAttr[idx + 1] = trail[j].y;
                positionAttr[idx + 2] = trail[j].z;
            }

            // Update color
            const color = this.colors[i];
            color.r += (targetColor.r - color.r) * 0.03;
            color.g += (targetColor.g - color.g) * 0.03;
            color.b += (targetColor.b - color.b) * 0.03;

            for (let j = 0; j < this.trailLength; j++) {
                const idx = (i * this.trailLength + j) * 3;
                colorAttr[idx] = color.r;
                colorAttr[idx + 1] = color.g;
                colorAttr[idx + 2] = color.b;
            }
        }

        this.geometry.attributes.position.needsUpdate = true;
        this.geometry.attributes.color.needsUpdate = true;
    }
}
