/**
 * Physics Manager for Project Celestial
 * All modes keep particles spread out - no clustering into light balls
 */

export const MODE_COLORS = {
    MOD_BOSTA: { primary: 0x444444, secondary: 0x111111 },
    MOD_AKIS: { primary: 0x00ffff, secondary: 0x0033ff },
    MOD_SERBEST: { primary: 0xff00aa, secondary: 0xaa00ff },
    MOD_GIRDAP: { primary: 0xff3300, secondary: 0x660000 },
    MOD_IKILI: { primary: 0x00ffaa, secondary: 0x00aa44 },
    MOD_UCLU: { primary: 0xffaa00, secondary: 0xff4400 },
    MOD_DORTLU: { primary: 0x00aaff, secondary: 0x0044ff },
    MOD_PATLAMA: { primary: 0xffffff, secondary: 0x8888ff }
};

export const MODE_PHYSICS = {
    MOD_BOSTA: {
        attraction: 0.005,  // Çok zayıf çekim
        spread: 0.4,        // Yüksek dağılım
        rotation: 0.01,     // Hafif dönüş
        minRadius: 4,       // Minimum mesafe - kümelenmesini önler
        trail: false,
        repulsion: false,
        splitTargets: 1
    },
    MOD_AKIS: {
        attraction: 0.08,   // Orta çekim - hepsi bir noktaya toplanmasın
        spread: 0.25,       // Dağınık spiral akış
        rotation: 0.02,     // Hafif spiral
        minRadius: 2,       // Yaklaşmasına izin ver ama yapışmasın
        trail: true,
        repulsion: false,
        splitTargets: 1
    },
    MOD_SERBEST: {
        attraction: 0.01,   // Çok zayıf
        spread: 0.6,        // Yüksek dağılım
        rotation: 0.005,
        minRadius: 5,
        trail: false,
        repulsion: false,
        splitTargets: 1
    },
    MOD_GIRDAP: {
        attraction: 0.06,   // DÜŞÜK çekim - merkeze yapışmasın
        spread: 0.15,
        rotation: 0.35,     // YÜKSEK dönüş - kara delik etkisi
        minRadius: 3,       // Merkeze çok yaklaşmasın
        trail: true,
        repulsion: false,
        splitTargets: 1
    },
    MOD_IKILI: {
        attraction: 0.06,
        spread: 0.2,
        rotation: 0.02,
        minRadius: 2,
        trail: true,
        repulsion: false,
        splitTargets: 2
    },
    MOD_UCLU: {
        attraction: 0.05,
        spread: 0.2,
        rotation: 0.02,
        minRadius: 2,
        trail: true,
        repulsion: false,
        splitTargets: 3
    },
    MOD_DORTLU: {
        attraction: 0.04,
        spread: 0.2,
        rotation: 0.02,
        minRadius: 2,
        trail: true,
        repulsion: false,
        splitTargets: 4
    },
    MOD_PATLAMA: {
        attraction: 0,
        spread: 2.0,
        rotation: 0,
        minRadius: 0,
        trail: true,
        repulsion: true,
        repulsionForce: 1.5,
        splitTargets: 1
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

        this.trail = false;
        this.repulsion = false;
        this.splitTargets = 1;

        this.currentColor = { r: 0.2, g: 0.2, b: 0.2 };
        this.lerpSpeed = 0.06;
    }

    setMode(mode) {
        if (mode !== this.targetMode && MODE_PHYSICS[mode]) {
            this.targetMode = mode;
            console.log(`🎮 Mod değişti: ${mode}`);
        }
    }

    update() {
        const targetPhysics = MODE_PHYSICS[this.targetMode] || MODE_PHYSICS.MOD_BOSTA;
        const targetColorHex = MODE_COLORS[this.targetMode] || MODE_COLORS.MOD_BOSTA;

        this.attraction = this.lerp(this.attraction, targetPhysics.attraction, this.lerpSpeed);
        this.spread = this.lerp(this.spread, targetPhysics.spread, this.lerpSpeed);
        this.rotation = this.lerp(this.rotation, targetPhysics.rotation, this.lerpSpeed);
        this.minRadius = this.lerp(this.minRadius, targetPhysics.minRadius || 2, this.lerpSpeed);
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
            splitTargets: this.splitTargets
        };
    }
}
