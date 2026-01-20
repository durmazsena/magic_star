/**
 * Physics Manager for Project Celestial
 * All modes keep particles spread out - no clustering into light balls
 */

export const MODE_COLORS = {
    MOD_BOSTA: { primary: 0x444444, secondary: 0x111111 },
    MOD_AKIS: { primary: 0x00a8a8, secondary: 0x004466 }, // DAHA MAT CYAN (0x00ffff -> 0x00a8a8)
    MOD_SERBEST: { primary: 0xff00aa, secondary: 0xaa00ff },
    MOD_GIRDAP: { primary: 0xff3300, secondary: 0x660000 },
    MOD_IKILI: { primary: 0x00ffaa, secondary: 0x00aa44 },
    MOD_UCLU: { primary: 0xffaa00, secondary: 0xff4400 },
    MOD_DORTLU: { primary: 0x00aaff, secondary: 0x0044ff },
    MOD_PATLAMA: { primary: 0xffffff, secondary: 0x8888ff }
};

export const MODE_PHYSICS = {
    MOD_BOSTA: {
        attraction: 0,
        spread: 0.05,
        rotation: 0,
        minRadius: 0,
        trail: false,
        repulsion: false,
        splitTargets: 1,
        friction: 0.85,
        glow: 0.5           // MAT
    },
    MOD_AKIS: {
        attraction: 0.012,
        spread: 0.1,
        rotation: 0,
        minRadius: 2.5,     // DAHA GENİŞ DAĞILIM (1.0 -> 2.5) - Üst üste binmeyi engeller
        trail: true,
        repulsion: false,
        splitTargets: 1,
        friction: 0.94,
        glow: 0.7           // NEON DEĞİL, DAHA MAT (1.3 -> 0.7)
    },
    MOD_SERBEST: {
        attraction: 0.005,
        spread: 0.5,
        rotation: 0,
        minRadius: 8,
        trail: false,
        repulsion: false,
        splitTargets: 1,
        friction: 0.95,
        glow: 1.0
    },
    MOD_GIRDAP: {
        attraction: 0.08,
        spread: 0.04,
        rotation: 0.08,
        minRadius: 1.0,
        trail: true,
        repulsion: false,
        splitTargets: 1,
        friction: 0.92,
        glow: 1.2           // Girdap parlak kalabilir
    },
    MOD_IKILI: {
        attraction: 0.018,
        spread: 0.12,
        rotation: 0,
        minRadius: 4,
        trail: true,
        repulsion: false,
        splitTargets: 2,
        friction: 0.92,
        glow: 1.0
    },
    MOD_UCLU: {
        attraction: 0.015,
        spread: 0.12,
        rotation: 0,
        minRadius: 3.5,
        trail: true,
        repulsion: false,
        splitTargets: 3,
        friction: 0.92,
        glow: 1.0
    },
    MOD_DORTLU: {
        attraction: 0.015,
        spread: 0.12,
        rotation: 0,
        minRadius: 3.5,
        trail: true,
        repulsion: false,
        splitTargets: 4,
        friction: 0.92,
        glow: 1.0
    },
    MOD_PATLAMA: {
        attraction: 0.0,
        spread: 2.5,
        rotation: 0,
        minRadius: 0,
        trail: true,
        repulsion: true,
        repulsionForce: 2.5,
        splitTargets: 1,
        friction: 0.90,
        glow: 1.5
    }
};

export class PhysicsManager {
    constructor() {
        this.targetMode = 'MOD_BOSTA';
        this.currentMode = 'MOD_BOSTA';

        this.attraction = 0.005;
        this.spread = 0.4;
        this.rotation = 0.01;
        this.minRadius = 4;
        this.repulsionForce = 0;
        this.glow = 1.0;

        this.trail = false;
        this.repulsion = false;
        this.splitTargets = 1;

        this.currentColor = { r: 0.2, g: 0.2, b: 0.2 };
        this.lerpSpeed = 0.06;
        this.friction = 0.95;
    }

    setMode(mode) {
        if (mode !== this.targetMode && MODE_PHYSICS[mode]) {
            this.targetMode = mode;
            console.log(`🎮 Mod değişti: ${mode}`, MODE_PHYSICS[mode]);
        }
    }

    update() {
        const targetPhysics = MODE_PHYSICS[this.targetMode] || MODE_PHYSICS.MOD_BOSTA;
        const targetColorHex = MODE_COLORS[this.targetMode] || MODE_COLORS.MOD_BOSTA;

        this.attraction = this.lerp(this.attraction, targetPhysics.attraction, this.lerpSpeed);
        this.spread = this.lerp(this.spread, targetPhysics.spread, this.lerpSpeed);
        this.rotation = this.lerp(this.rotation, targetPhysics.rotation, this.lerpSpeed);
        this.minRadius = this.lerp(this.minRadius, targetPhysics.minRadius || 2, this.lerpSpeed);
        this.friction = this.lerp(this.friction, targetPhysics.friction || 0.95, this.lerpSpeed);
        this.glow = this.lerp(this.glow, targetPhysics.glow || 1.0, this.lerpSpeed);

        this.repulsionForce = this.lerp(
            this.repulsionForce,
            targetPhysics.repulsion ? targetPhysics.repulsionForce : 0,
            this.lerpSpeed
        );

        this.trail = targetPhysics.trail;
        this.repulsion = targetPhysics.repulsion;
        this.splitTargets = targetPhysics.splitTargets;

        const targetRGB = this.hexToRGB(targetColorHex.primary);
        this.currentColor.r = this.lerp(this.currentColor.r, targetRGB.r, 0.03);
        this.currentColor.g = this.lerp(this.currentColor.g, targetRGB.g, 0.03);
        this.currentColor.b = this.lerp(this.currentColor.b, targetRGB.b, 0.03);

        this.currentMode = this.targetMode;
    }

    lerp(start, end, factor) {
        return start + (end - start) * factor;
    }

    hexToRGB(hex) {
        return {
            r: ((hex >> 16) & 255) / 255,
            g: ((hex >> 8) & 255) / 255,
            b: (hex & 255) / 255
        };
    }

    getColor() {
        return this.currentColor;
    }

    getPhysics() {
        return {
            attraction: this.attraction,
            spread: this.spread,
            rotation: this.rotation,
            minRadius: this.minRadius,
            trail: this.trail,
            repulsion: this.repulsion,
            repulsionForce: this.repulsionForce,
            splitTargets: this.splitTargets,
            friction: this.friction,
            glow: this.glow
        };
    }
}
