import * as S3 from './s3_clouds.js';
export async function build() {
  const b = await S3.build();
  return { scene: b.scene, camera: b.camera, bloom: b.bloom, exposure: b.exposure,
    frame(shot, t, dur) { b.update(Math.min(1.2, t / dur * 1.2)); } };
}
