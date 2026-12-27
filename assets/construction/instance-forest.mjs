import { InstancedMesh, Matrix4 } from "three";
/** Call once per species per spatial chunk. matrices use the tree base as origin. */
export function instanceForest(gltf, matrices) {
  const meshes = [];
  gltf.scene.updateMatrixWorld(true);
  gltf.scene.traverse((obj) => {
    if (obj.isMesh) meshes.push(obj);
  });
  if (meshes.length !== 1 || !matrices.length)
    throw Error("Expected one forest mesh and at least one instance");
  const source = meshes[0],
    tmp = new Matrix4();
  const trees = new InstancedMesh(
    source.geometry,
    source.material,
    matrices.length,
  );
  matrices.forEach((m, i) =>
    trees.setMatrixAt(i, tmp.multiplyMatrices(m, source.matrixWorld)),
  );
  trees.instanceMatrix.needsUpdate = true;
  trees.computeBoundingBox();
  trees.computeBoundingSphere();
  trees.castShadow = trees.receiveShadow = true;
  return trees;
}
