"use client";

import { useRef, useMemo } from "react";
import { Canvas, useFrame } from "@react-three/fiber";
import { Float, MeshDistortMaterial, Sparkles, Line } from "@react-three/drei";
import * as THREE from "three";

// ── Floating orb with distortion ─────────────────────────
function FloatingOrb({ position, color, speed = 1, scale = 1 }: {
  position: [number, number, number];
  color: string;
  speed?: number;
  scale?: number;
}) {
  const ref = useRef<THREE.Mesh>(null);
  useFrame((state) => {
    if (ref.current) {
      ref.current.rotation.x = Math.sin(state.clock.elapsedTime * speed * 0.3) * 0.2;
      ref.current.rotation.y += 0.005 * speed;
    }
  });

  return (
    <Float speed={speed} rotationIntensity={0.4} floatIntensity={0.8}>
      <mesh ref={ref} position={position} scale={scale}>
        <icosahedronGeometry args={[1, 4]} />
        <MeshDistortMaterial
          color={color}
          roughness={0.2}
          metalness={0.8}
          distort={0.3}
          speed={2}
          transparent
          opacity={0.7}
        />
      </mesh>
    </Float>
  );
}

// ── Network connections (lines between nodes) ────────────
function NetworkLines() {
  const ref = useRef<THREE.Group>(null);
  const nodes = useMemo(() => {
    const pts: THREE.Vector3[] = [];
    for (let i = 0; i < 20; i++) {
      pts.push(new THREE.Vector3(
        (Math.random() - 0.5) * 8,
        (Math.random() - 0.5) * 6,
        (Math.random() - 0.5) * 4,
      ));
    }
    return pts;
  }, []);

  const lines = useMemo(() => {
    const result: [THREE.Vector3, THREE.Vector3][] = [];
    for (let i = 0; i < nodes.length; i++) {
      for (let j = i + 1; j < nodes.length; j++) {
        if (nodes[i].distanceTo(nodes[j]) < 3.5) {
          result.push([nodes[i], nodes[j]]);
        }
      }
    }
    return result;
  }, [nodes]);

  useFrame((state) => {
    if (ref.current) {
      ref.current.rotation.y = Math.sin(state.clock.elapsedTime * 0.1) * 0.15;
      ref.current.rotation.x = Math.cos(state.clock.elapsedTime * 0.08) * 0.1;
    }
  });

  return (
    <group ref={ref}>
      {/* Nodes */}
      {nodes.map((pos, i) => (
        <mesh key={i} position={pos}>
          <sphereGeometry args={[0.06, 16, 16]} />
          <meshStandardMaterial color="#e67e22" emissive="#e67e22" emissiveIntensity={0.5} />
        </mesh>
      ))}
      {/* Lines */}
      {lines.map(([a, b], i) => (
        <Line
          key={i}
          points={[a.toArray(), b.toArray()]}
          color="#e67e22"
          lineWidth={1}
          opacity={0.15}
          transparent
        />
      ))}
    </group>
  );
}

// ── Login page scene ─────────────────────────────────────
export function LoginScene() {
  return (
    <div className="fixed inset-0 -z-10 pointer-events-none">
      <Canvas camera={{ position: [0, 0, 6], fov: 50 }}>
        <ambientLight intensity={0.3} />
        <directionalLight position={[5, 5, 5]} intensity={0.8} />
        <pointLight position={[-3, 2, 4]} intensity={0.5} color="#e67e22" />

        <FloatingOrb position={[-2.5, 1.5, -1]} color="#e67e22" speed={0.8} scale={0.6} />
        <FloatingOrb position={[2.8, -1.2, -2]} color="#f39c12" speed={1.2} scale={0.4} />
        <FloatingOrb position={[0, 2.5, -3]} color="#d35400" speed={0.6} scale={0.3} />

        <Sparkles count={60} size={2} scale={10} speed={0.3} color="#e67e22" opacity={0.3} />
      </Canvas>
    </div>
  );
}

// ── Dashboard network scene ──────────────────────────────
export function DashboardScene() {
  return (
    <div className="absolute inset-0 -z-10 pointer-events-none opacity-40">
      <Canvas camera={{ position: [0, 0, 8], fov: 45 }}>
        <ambientLight intensity={0.2} />
        <pointLight position={[3, 3, 5]} intensity={0.4} color="#e67e22" />

        <NetworkLines />
        <Sparkles count={40} size={1.5} scale={12} speed={0.2} color="#f39c12" opacity={0.2} />
      </Canvas>
    </div>
  );
}

// ── Floating deal icon for hero sections ─────────────────
export function DealOrb() {
  return (
    <div className="w-32 h-32">
      <Canvas camera={{ position: [0, 0, 3], fov: 50 }}>
        <ambientLight intensity={0.5} />
        <pointLight position={[2, 2, 2]} intensity={1} color="#e67e22" />
        <FloatingOrb position={[0, 0, 0]} color="#e67e22" speed={1.5} scale={0.8} />
        <Sparkles count={20} size={2} scale={3} speed={0.5} color="#f39c12" opacity={0.5} />
      </Canvas>
    </div>
  );
}
