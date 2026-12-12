// Bake static parts in local metres into a single indexed mesh with vertex colours.
// Rectangular patches use top-left atlas coordinates and can wrap curved surfaces.
export class MeshBatch {
  constructor(three, width = 1, height = 1, white = [0, 0]) {
    this.T = three;
    this.width = width;
    this.height = height;
    this.white = white;
    this.positions = [];
    this.normals = [];
    this.indices = [];
    this.colors = [];
    this.uv = [];
    this.color = new three.Color();
  }
  append(g, color, panel, flip = false) {
    const offset = this.positions.length / 3,
      {position, normal, uv} = g.attributes;
    const [x, y, w = 0, h = 0] = panel || this.white;
    const tint = this.color.set(color);
    for (let i = 0; i < position.count; i++) {
      this.positions.push(position.getX(i), position.getY(i), position.getZ(i));
      this.normals.push(normal.getX(i), normal.getY(i), normal.getZ(i));
      this.colors.push(tint.r, tint.g, tint.b);
      const u = panel ? uv.getX(i) : 0,
        v = panel ? uv.getY(i) : 0;
      this.uv.push((x + w * (flip ? 1 - u : u)) / this.width, 1 - (y + v * h) / this.height);
    }
    if (g.index) for (const i of g.index.array) this.indices.push(offset + i);
    else for (let i = 0; i < position.count; i++) this.indices.push(offset + i);
    g.dispose();
  }
  surface(cols, rows, point, color, panel, flip = false) {
    const T = this.T,
      g = new T.BufferGeometry(),
      p = [],
      uv = [],
      idx = [];
    for (let j = 0; j <= rows; j++)
      for (let i = 0; i <= cols; i++) {
        const u = i / cols,
          v = j / rows;
        p.push(...point(u, v, i, j));
        uv.push(u, v);
        if (i && j) {
          const k = j * (cols + 1) + i,
            a = k - cols - 2;
          idx.push(a, k - 1, a + 1, a + 1, k - 1, k);
        }
      }
    g.setAttribute('position', new T.Float32BufferAttribute(p, 3));
    g.setAttribute('uv', new T.Float32BufferAttribute(uv, 2));
    g.setIndex(idx);
    g.computeVertexNormals();
    this.append(g, color, panel, flip);
  }
  box(at, size, color, rotation = [0, 0, 0]) {
    const g = new this.T.BoxGeometry(...size);
    g.applyQuaternion(new this.T.Quaternion().setFromEuler(new this.T.Euler(...rotation)));
    this.append(g.translate(...at), color);
  }
  rod(a, b, r, color, segments = 7) {
    const T = this.T,
      axis = new T.Vector3(...b).sub(new T.Vector3(...a));
    const g = new T.CylinderGeometry(r, r, axis.length(), segments);
    g.applyQuaternion(new T.Quaternion().setFromUnitVectors(new T.Vector3(0, 1, 0), axis.normalize()));
    this.append(g.translate(...a.map((v, i) => (v + b[i]) * 0.5)), color);
  }
  geometry() {
    const T = this.T,
      g = new T.BufferGeometry();
    for (const [key, array, n] of [
      ['position', this.positions, 3],
      ['normal', this.normals, 3],
      ['color', this.colors, 3],
      ['uv', this.uv, 2],
    ])
      g.setAttribute(key, new T.Float32BufferAttribute(array, n));
    g.setIndex(this.indices);
    return g;
  }
}
