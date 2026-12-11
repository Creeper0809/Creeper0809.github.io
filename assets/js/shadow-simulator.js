(function () {
  'use strict';

  var TAU = 2 * Math.PI;

  function parseRoom(text) {
    var lines = text.trim().split(/\r?\n/).map(function (line) { return line.trim(); });
    if (/^\d+\s+\d+$/.test(lines[0])) {
      var size = lines.shift().split(/\s+/).map(Number);
      if (lines.length !== size[0] || lines.some(function (row) { return row.length !== size[1]; })) {
        throw new Error('첫 줄의 행·열 수와 방의 크기가 다릅니다.');
      }
    }
    if (!lines.length || !lines[0].length || lines.length > 20 || lines[0].length > 20) {
      throw new Error('시뮬레이터에서는 가로·세로 1~20칸의 방을 사용할 수 있습니다.');
    }
    if (lines.some(function (row) { return row.length !== lines[0].length || /[^.#*]/.test(row); })) {
      throw new Error('각 행의 길이를 맞추고 ., #, *만 입력해 주세요.');
    }
    if ((lines.join('').match(/\*/g) || []).length !== 1) {
      throw new Error('광원(*)을 정확히 하나 넣어 주세요.');
    }
    return lines.map(function (row) { return row.split(''); });
  }

  // Keep only exposed wall edges, then merge collinear unit edges.
  function geometry(room) {
    var rows = room.length, cols = room[0].length;
    var horizontal = new Map(), vertical = new Map(), vertices = new Map(), walls = 0, source;
    function add(map, axis, start) {
      if (!map.has(axis)) map.set(axis, new Set());
      map.get(axis).add(start);
      // Keep junctions where diagonal walls touch even if both edges are merged.
      for (var offset = 0; offset <= 1; offset++) {
        var p = map === horizontal ? { x: start + offset, y: axis } : { x: axis, y: start + offset };
        vertices.set(p.x + ',' + p.y, p);
      }
    }
    for (var y = 0; y < rows; y++) {
      for (var x = 0; x < cols; x++) {
        if (room[y][x] === '*') source = { x: x + 0.5, y: y + 0.5 };
        if (room[y][x] !== '#') continue;
        walls++;
        if (y === 0 || room[y - 1][x] !== '#') add(horizontal, y, x);
        if (y === rows - 1 || room[y + 1][x] !== '#') add(horizontal, y + 1, x);
        if (x === 0 || room[y][x - 1] !== '#') add(vertical, x, y);
        if (x === cols - 1 || room[y][x + 1] !== '#') add(vertical, x + 1, y);
      }
    }
    for (var c = 0; c < cols; c++) { add(horizontal, 0, c); add(horizontal, rows, c); }
    for (var r = 0; r < rows; r++) { add(vertical, 0, r); add(vertical, cols, r); }
    var segments = [];
    function merge(map, horizontalAxis) {
      map.forEach(function (set, axis) {
        var starts = Array.from(set).sort(function (a, b) { return a - b; });
        for (var i = 0; i < starts.length;) {
          var start = starts[i], end = start + 1;
          while (++i < starts.length && starts[i] === end) end++;
          var a = horizontalAxis ? { x: start, y: axis } : { x: axis, y: start };
          var b = horizontalAxis ? { x: end, y: axis } : { x: axis, y: end };
          segments.push([a, b]);
          vertices.set(a.x + ',' + a.y, a);
          vertices.set(b.x + ',' + b.y, b);
        }
      });
    }
    merge(horizontal, true); merge(vertical, false);
    return { rows: rows, cols: cols, walls: walls, source: source,
      segments: segments, vertices: Array.from(vertices.values()) };
  }

  function cast(source, angle, segments) {
    var dx = Math.cos(angle), dy = Math.sin(angle), best = Infinity;
    segments.forEach(function (seg) {
      var a = seg[0], b = seg[1], sx = b.x - a.x, sy = b.y - a.y;
      var qx = a.x - source.x, qy = a.y - source.y;
      var den = dx * sy - dy * sx;
      if (Math.abs(den) < 1e-14) return;
      var t = (qx * sy - qy * sx) / den;
      var u = (qx * dy - qy * dx) / den;
      if (t >= 0 && u >= -1e-12 && u <= 1 + 1e-12 && t < best) best = t;
    });
    return { x: source.x + best * dx, y: source.y + best * dy, angle: angle };
  }

  function calculate(room) {
    var data = geometry(room), angles = [];
    data.vertices.forEach(function (v) {
      var angle = Math.atan2(v.y - data.source.y, v.x - data.source.x);
      // Both sides of a corner are necessary at a visibility discontinuity.
      [-1e-10, 0, 1e-10].forEach(function (offset) { angles.push((angle + offset + TAU) % TAU); });
    });
    angles.sort(function (a, b) { return a - b; });
    data.polygon = angles.map(function (angle) { return cast(data.source, angle, data.segments); });
    var twice = 0;
    data.polygon.forEach(function (p, i) {
      var q = data.polygon[(i + 1) % data.polygon.length];
      twice += p.x * q.y - q.x * p.y;
    });
    data.lit = Math.abs(twice) / 2;
    data.shadow = Math.max(0, data.rows * data.cols - data.walls - data.lit);
    return data;
  }

  // The same geometry functions are used by the widget and the Node checks.
  if (typeof module !== 'undefined' && module.exports) module.exports = { parseRoom: parseRoom, calculate: calculate };
  if (typeof document === 'undefined') return;
  var root = document.getElementById('shadow-simulator');
  if (!root) return;

  var presets = [
    '5 6\n.*#...\n......\n.#...#\n.....#\n.....#',
    '3 7\n.#....*\n##.....\n#......',
    '6 10\n..........\n..........\n..........\n###..#####\n..........\n*.........',
    '6 11\n...........\n...........\n......#....\n........#..\n..........#\n..........*',
    '1 1\n*'
  ];
  function el(name) { return root.querySelector('[data-shadow="' + name + '"]'); }
  var canvas = el('canvas'), ctx = canvas.getContext('2d');
  var room = parseRoom(presets[0]), initial = presets[0], data, history = [];
  var tool = 'wall', drag = null, cursor = { x: 0, y: 0 }, scale, raf = 0;
  var input = el('input'), status = el('status');
  function serialize() { return room.length + ' ' + room[0].length + '\n' + room.map(function (r) { return r.join(''); }).join('\n'); }
  function remember() { history.push(serialize()); if (history.length > 40) history.shift(); }
  function tell(message) { status.textContent = message; }
  function refresh() {
    data = calculate(room);
    input.value = serialize();
    el('lit').textContent = data.lit.toFixed(6);
    el('shadow').textContent = data.shadow.toFixed(6);
    el('walls').textContent = data.walls;
    el('undo').disabled = history.length === 0;
    canvas.setAttribute('aria-label', data.rows + '행 ' + data.cols + '열의 방. 방향키로 칸을 선택하고 Enter로 편집합니다.');
    draw();
  }
  function schedule() {
    if (!raf) raf = requestAnimationFrame(function () { raf = 0; refresh(); });
  }
  function draw() {
    var width = canvas.getBoundingClientRect().width;
    if (!width || !data) return;
    var ratio = window.devicePixelRatio || 1;
    scale = width / data.cols;
    var height = scale * data.rows;
    canvas.style.height = height + 'px';
    canvas.width = Math.round(width * ratio); canvas.height = Math.round(height * ratio);
    ctx.setTransform(ratio, 0, 0, ratio, 0, 0);
    ctx.fillStyle = '#273449'; ctx.fillRect(0, 0, width, height);
    ctx.beginPath();
    data.polygon.forEach(function (p, i) { if (i) ctx.lineTo(p.x * scale, p.y * scale); else ctx.moveTo(p.x * scale, p.y * scale); });
    ctx.closePath(); ctx.fillStyle = '#fff0b8'; ctx.fill();
    if (el('rays').checked) {
      ctx.strokeStyle = 'rgba(195, 127, 24, 0.22)'; ctx.lineWidth = 1;
      // Draw distinct corner directions; the ±epsilon rays overlap visually.
      data.vertices.forEach(function (v) {
        var hit = cast(data.source, Math.atan2(v.y - data.source.y, v.x - data.source.x), data.segments);
        ctx.beginPath(); ctx.moveTo(data.source.x * scale, data.source.y * scale); ctx.lineTo(hit.x * scale, hit.y * scale); ctx.stroke();
      });
    }
    for (var y = 0; y < data.rows; y++) for (var x = 0; x < data.cols; x++) {
      if (room[y][x] === '#') {
        ctx.fillStyle = '#65748a'; ctx.fillRect(x * scale, y * scale, scale, scale);
        ctx.strokeStyle = 'rgba(255,255,255,.2)'; ctx.lineWidth = 1;
        ctx.strokeRect(x * scale + 3, y * scale + 3, Math.max(0, scale - 6), Math.max(0, scale - 6));
      }
    }
    ctx.strokeStyle = 'rgba(120,138,160,.28)'; ctx.lineWidth = 1;
    ctx.beginPath();
    for (var col = 0; col <= data.cols; col++) { ctx.moveTo(col * scale, 0); ctx.lineTo(col * scale, height); }
    for (var row = 0; row <= data.rows; row++) { ctx.moveTo(0, row * scale); ctx.lineTo(width, row * scale); }
    ctx.stroke();
    if (el('polygon').checked) {
      ctx.beginPath(); data.polygon.forEach(function (p, i) { if (i) ctx.lineTo(p.x * scale, p.y * scale); else ctx.moveTo(p.x * scale, p.y * scale); });
      ctx.closePath(); ctx.strokeStyle = '#129e9b'; ctx.lineWidth = 2; ctx.stroke();
      data.polygon.forEach(function (p) { ctx.beginPath(); ctx.arc(p.x * scale, p.y * scale, 2.2, 0, TAU); ctx.fillStyle = '#087f80'; ctx.fill(); });
    }
    var sx = data.source.x * scale, sy = data.source.y * scale;
    ctx.beginPath(); ctx.arc(sx, sy, Math.max(3, Math.min(9, scale * .15)), 0, TAU);
    ctx.fillStyle = '#ed9834'; ctx.fill(); ctx.strokeStyle = '#fff'; ctx.lineWidth = 2; ctx.stroke();
    if (document.activeElement === canvas) {
      ctx.strokeStyle = '#4adee0'; ctx.lineWidth = 3;
      ctx.strokeRect(cursor.x * scale + 2, cursor.y * scale + 2, scale - 4, scale - 4);
    }
  }
  function chooseTool(value) {
    tool = value;
    root.querySelectorAll('[data-tool]').forEach(function (button) { button.setAttribute('aria-pressed', String(button.dataset.tool === tool)); });
    tell(tool === 'light' ? '빈 칸을 누르거나 드래그해 광원을 옮기세요.' : '칸을 누르거나 드래그해 벽을 그리세요. 벽에서 시작하면 지웁니다.');
  }
  function cell(event) {
    var rect = canvas.getBoundingClientRect();
    return { x: Math.floor((event.clientX - rect.left) / rect.width * room[0].length),
      y: Math.floor((event.clientY - rect.top) / rect.height * room.length) };
  }
  function edit(p, action) {
    if (p.x < 0 || p.y < 0 || p.x >= room[0].length || p.y >= room.length) return;
    cursor = p;
    if (action === 'light') {
      if (room[p.y][p.x] === '#') { tell('광원은 벽이 없는 칸으로 옮길 수 있습니다.'); return; }
      if (room[p.y][p.x] === '*') return;
      room.forEach(function (row) { var i = row.indexOf('*'); if (i >= 0) row[i] = '.'; });
      room[p.y][p.x] = '*';
    } else {
      if (room[p.y][p.x] === '*') { tell('광원이 있는 칸에는 벽을 놓을 수 없습니다.'); return; }
      room[p.y][p.x] = action;
    }
    schedule();
  }
  canvas.addEventListener('pointerdown', function (event) {
    if (event.button !== 0 || drag) return;
    var p = cell(event); if (p.x < 0 || p.y < 0 || p.x >= room[0].length || p.y >= room.length) return;
    remember();
    drag = { id: event.pointerId, action: tool === 'light' || room[p.y][p.x] === '*' ? 'light' : room[p.y][p.x] === '#' ? '.' : '#' };
    canvas.setPointerCapture(event.pointerId); edit(p, drag.action); event.preventDefault();
  });
  canvas.addEventListener('pointermove', function (event) { if (drag && drag.id === event.pointerId) edit(cell(event), drag.action); });
  function endDrag(event) { if (drag && drag.id === event.pointerId) { drag = null; schedule(); } }
  canvas.addEventListener('pointerup', endDrag); canvas.addEventListener('pointercancel', endDrag);
  canvas.addEventListener('lostpointercapture', endDrag);
  canvas.addEventListener('keydown', function (event) {
    var moves = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] };
    if (moves[event.key]) {
      cursor.x = Math.max(0, Math.min(room[0].length - 1, cursor.x + moves[event.key][0]));
      cursor.y = Math.max(0, Math.min(room.length - 1, cursor.y + moves[event.key][1])); draw(); event.preventDefault();
    } else if (event.key === 'Enter' || event.key === ' ') {
      remember(); edit(cursor, tool === 'light' ? 'light' : room[cursor.y][cursor.x] === '#' ? '.' : '#'); schedule(); event.preventDefault();
    }
  });
  canvas.addEventListener('focus', draw); canvas.addEventListener('blur', draw);
  root.querySelectorAll('[data-tool]').forEach(function (b) { b.addEventListener('click', function () { chooseTool(b.dataset.tool); }); });
  ['rays', 'polygon'].forEach(function (name) { el(name).addEventListener('change', draw); });
  el('preset').addEventListener('change', function () {
    remember(); initial = presets[Number(this.value)]; room = parseRoom(initial); cursor = { x: 0, y: 0 };
    refresh(); tell('예제 ' + (Number(this.value) + 1) + '을 불러왔습니다.');
  });
  el('reset').addEventListener('click', function () { remember(); room = parseRoom(initial); cursor = { x: 0, y: 0 }; refresh(); tell('처음 배치로 되돌렸습니다.'); });
  el('undo').addEventListener('click', function () { if (history.length) { room = parseRoom(history.pop()); cursor = { x: 0, y: 0 }; refresh(); tell('이전 배치로 되돌렸습니다.'); } });
  el('clear').addEventListener('click', function () { remember(); room.forEach(function (row) { row.forEach(function (ch, i) { if (ch === '#') row[i] = '.'; }); }); refresh(); tell('벽을 모두 지웠습니다.'); });
  el('apply').addEventListener('click', function () {
    try { var next = parseRoom(input.value); remember(); room = next; initial = serialize(); cursor = { x: 0, y: 0 }; refresh(); tell('입력한 방을 적용했습니다.'); }
    catch (error) { tell(error.message); }
  });
  if (typeof ResizeObserver !== 'undefined') new ResizeObserver(draw).observe(canvas.parentElement);
  else window.addEventListener('resize', draw);
  refresh();
}());
