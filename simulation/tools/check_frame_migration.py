# SPDX-FileCopyrightText: 2026 Luis Henrique Cassis Fagundes
# SPDX-License-Identifier: AGPL-3.0-or-later
"""P1-09 bounded public reproducer: moving-root mesh/export vs generated SCAD.

No production migration is active. The rejected candidate and its full
validation helper/tests remain in ignored _build_p1-09_evidence/. This finding
tests the installed framework, not a universal impossibility of workarounds.
"""

import argparse
import ast
import hashlib
import json
import logging
import operator
import os
from pathlib import Path
import re
import shutil
import subprocess
import time

import numpy as np
import trimesh

from machinome.node.assembly import AssemblyNode
from machinome.node.frames import Frame
from machinome.simulation import Driver

from simulation.body import BodyTop


EVIDENCE = Path('_build_p1-09_evidence')
CLI = '/home/asa/devel/machinome/.venv/bin/machinome'
RECORDED_FRAMEWORK_PIN = '6cc56a24529a47f3cb988754ece7d5ab654c5cc3'
SEAT = (-28., -48., -29.15)
STATES = {
    'default': dict(roll=0., pitch=0., yaw=0., height=40., time=0.),
    'compound': dict(roll=12., pitch=-12., yaw=18., height=55., time=0.),
}


def rotation(angle, axis):
    axis = np.array(axis, dtype=float)
    axis /= np.linalg.norm(axis)
    x, y, z = axis
    skew = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
    radians = np.deg2rad(angle)
    result = np.eye(4)
    result[:3, :3] = np.eye(3) + np.sin(radians) * skew + (1 - np.cos(radians)) * (skew @ skew)
    return result


def translation(vector):
    result = np.eye(4)
    result[:3, 3] = vector
    return result


def body_pose(state):
    return (translation((0., 0., state['height'] + 29.15))
            @ rotation(state['yaw'], (0., 0., 1.))
            @ rotation(state['pitch'], (0., 1., 0.))
            @ rotation(state['roll'], (1., 0., 0.)))


def world_matrix(local, world):
    left, right = local - local.mean(axis=0), world - world.mean(axis=0)
    u, _, vt = np.linalg.svd(left.T @ right)
    correction = np.eye(3)
    correction[2, 2] = np.linalg.det(u @ vt)
    attitude = (u @ correction @ vt).T
    offset = world.mean(axis=0) - attitude @ local.mean(axis=0)
    matrix = np.eye(4)
    matrix[:3, :3], matrix[:3, 3] = attitude, offset
    residual = float(np.abs(local @ attitude.T + offset - world).max())
    if residual > 1e-8:
        raise AssertionError(f'public local/world vertex correspondence lost: {residual}')
    return matrix, residual


class ControlPlate(BodyTop):
    stl_source = '../../CAD Files/Body Top.stl'
    control_datum = Frame()


class RootMotionControl(AssemblyNode):
    """One directly mated scalar child; public common motion on the root."""
    roll = Driver(default=0., unit='deg')
    pitch = Driver(default=0., unit='deg')
    yaw = Driver(default=0., unit='deg')
    height = Driver(default=40., unit='mm')
    seat = Frame(at=SEAT)
    plate = ControlPlate()
    hold = plate.control_datum.on(seat)

    def simulate(self):
        self.rotate(self.roll, (1., 0., 0.))
        self.rotate(self.pitch, (0., 1., 0.))
        self.rotate(self.yaw, (0., 0., 1.))
        self.translate((0., 0., self.height + 29.15))


class UnoptimizedRootMotionControl(RootMotionControl):
    """Documented public SCAD option; no production/default change."""
    optimize = False


class ChildMotionControl(AssemblyNode):
    """Scalar original-style counterpart; stationary root, same world plate."""
    roll = Driver(default=0., unit='deg')
    pitch = Driver(default=0., unit='deg')
    yaw = Driver(default=0., unit='deg')
    height = Driver(default=40., unit='mm')
    plate = ControlPlate()

    def simulate(self):
        self.plate.translate(SEAT)
        self.plate.rotate(self.roll, (1., 0., 0.))
        self.plate.rotate(self.pitch, (0., 1., 0.))
        self.plate.rotate(self.yaw, (0., 0., 1.))
        self.plate.translate((0., 0., self.height + 29.15))


def publication_frames(document, state):
    """Evaluate every actual serialized operation; reject unknown AST/ops."""
    scope = dict(state)
    binary = {ast.Add: operator.add, ast.Sub: operator.sub,
              ast.Mult: operator.mul, ast.Div: operator.truediv}

    def number(value):
        if not isinstance(value, str):
            return float(value)
        def evaluate(item):
            if isinstance(item, ast.Constant) and isinstance(item.value, (int, float)):
                return item.value
            if isinstance(item, ast.Name):
                return scope[item.id]
            if isinstance(item, ast.BinOp) and type(item.op) in binary:
                return binary[type(item.op)](evaluate(item.left), evaluate(item.right))
            if isinstance(item, ast.UnaryOp) and isinstance(item.op, (ast.UAdd, ast.USub)):
                return evaluate(item.operand) * (-1 if isinstance(item.op, ast.USub) else 1)
            raise AssertionError(f'unsupported control expression: {value}')
        return float(evaluate(ast.parse(value.replace('$t', 'time'), mode='eval').body))
    for binding in document.get('bindings', []):
        scope[binding['name']] = number(binding['expression'])
    result = {}
    def visit(node, path, parent):
        local = np.eye(4)
        for operation in node['operations']:
            if operation[0] == 't':
                step = translation([number(value) for value in operation[1]])
            elif operation[0] == 'r':
                step = rotation(number(operation[1]), [number(value) for value in operation[2]])
            else:
                raise AssertionError(f'unsupported control operation: {operation}')
            local = step @ local
        result[path] = world = parent @ local
        for child in node.get('children', []):
            visit(child, f'{path}.{child["name"]}' if path else child['name'], world)
    visit(document['root'], '', np.eye(4))
    return result


def run(command, log, env=None):
    with log.open('w') as stream:
        process = subprocess.run(command, stdout=stream, stderr=subprocess.STDOUT,
                                 text=True, env=env or os.environ.copy())
    if process.returncode:
        raise AssertionError(f'command failed ({process.returncode}): {command}; see {log}')
    return dict(command=command, log=str(log), exit_code=process.returncode)


def scad_plate_frame(path):
    """Complete numeric transforms enclosing the sole imported scalar plate."""
    source = path.read_text()
    if source.count('import(') != 1:
        raise AssertionError('scalar SCAD must import exactly one plate')
    prefix = source.split('import(', 1)[0]
    pattern = r'translate\(v = (\[[^\]]+\])\)|rotate\(a = ([^,]+), v = (\[[^\]]+\])\)'
    result = np.eye(4)
    for match in re.finditer(pattern, prefix):
        if match.group(1):
            step = translation(ast.literal_eval(match.group(1)))
        else:
            step = rotation(float(match.group(2)), ast.literal_eval(match.group(3)))
        result = result @ step
    if any(token in prefix for token in ('multmatrix(', 'scale(', 'mirror(')):
        raise AssertionError('unexpected scalar SCAD transform')
    return result


def probe(tag, kind, state):
    """Public snapshot, immediate SCAD+raw-asset archival, then actual STL render."""
    live, archive = (EVIDENCE / f'{tag}-{suffix}' for suffix in ('live', 'scad'))
    if live.exists():
        raise AssertionError('refusing to overwrite existing probe artifacts')
    archive.mkdir(parents=True, exist_ok=False)
    ref = f'simulation.tools.check_frame_migration:{kind.__name__}'
    command = [CLI, 'snapshot', ref, '--camera', '0,0,35,60,0,35,600',
               '--imgsize', '1200x900', '-o', str(EVIDENCE / f'{tag}.png')]
    for name, value in state.items():
        command += ['--time', str(value)] if name == 'time' else ['--drive', f'{name}={value}']
    env = {**os.environ, 'SOLID_BUILD_DIR': str(live), 'PYTHONUNBUFFERED': '1'}
    log = EVIDENCE / f'{tag}-snapshot.log'
    with log.open('w') as stream:
        process = subprocess.Popen(command, stdout=stream, stderr=subprocess.STDOUT,
                                   text=True, env=env)
        while process.poll() is None:
            for source in list(live.rglob('*.scad')) + list(live.rglob('*.stl')):
                target = archive / source.relative_to(live)
                target.parent.mkdir(parents=True, exist_ok=True)
                try:
                    raw = source.read_bytes()
                except FileNotFoundError:
                    continue
                if target.exists() and target.read_bytes() != raw:
                    process.terminate()
                    process.wait()
                    raise AssertionError('public artifact changed during archival')
                if not target.exists():
                    target.write_bytes(raw)
            time.sleep(.01)
    paths = tuple(archive.rglob('*.scad'))
    if process.returncode or len(paths) != 1:
        raise AssertionError('snapshot failed or scalar SCAD archival incomplete')
    scad = paths[0]
    rendered = EVIDENCE / f'{tag}-rendered.stl'
    rendered_command = ['/usr/bin/openscad', '--export-format', 'binstl', '-o', str(rendered), str(scad)]
    rendering = run(rendered_command, EVIDENCE / f'{tag}-render.log')
    publication = run([CLI, 'build', ref], EVIDENCE / f'{tag}-publication.log', env)

    root = kind()
    root.set_state(**state)
    root.assemble()
    root.build_stls()
    local = trimesh.load_mesh(root.plate.stl_file, process=True).vertices
    measured, residual = world_matrix(local, root.plate.mesh.vertices)
    expected = body_pose(state) @ translation(SEAT)
    document = json.loads((live / 'viewer.json').read_text())
    exported = publication_frames(document, state)['plate']
    scad_frame = scad_plate_frame(scad)
    predicted_bounds = trimesh.transform_points(local, scad_frame).min(axis=0), trimesh.transform_points(local, scad_frame).max(axis=0)
    rendered_bounds = trimesh.load_mesh(rendered, process=True).bounds
    render_error = float(np.abs(rendered_bounds - np.array(predicted_bounds)).max())
    world_bounds = root.plate.mesh.bounds
    raw_models = [archive / model for piece in document['pieces'] for model in piece['models']]
    if len(raw_models) != 1 or raw_models[0].read_bytes() != Path(root.plate.stl_file).read_bytes():
        raise AssertionError('archived scalar raw STL differs from actual local geometry')
    result = dict(kind=kind.__name__, state=state, snapshot_command=command, snapshot_log=str(log),
                  scad=str(scad), raw_model=str(raw_models[0]),
                  raw_sha256=hashlib.sha256(raw_models[0].read_bytes()).hexdigest(),
                  rendering=rendering, publication=publication, measured_world_matrix=measured.tolist(),
                  expected_world_matrix=expected.tolist(), generated_scad_matrix=scad_frame.tolist(),
                  mesh_matrix_error=float(np.abs(measured - expected).max()),
                  export_matrix_error=float(np.abs(exported - expected).max()),
                  fit_residual_mm=residual, scad_matrix_error=float(np.abs(scad_frame - expected).max()),
                  rendered_bounds=rendered_bounds.tolist(), world_mesh_bounds=world_bounds.tolist(),
                  rendered_bounds_vs_scad_error_mm=render_error,
                  rendered_bounds_vs_world_error_mm=float(np.abs(rendered_bounds - world_bounds).max()),
                  render_bounds_tolerance_mm=3e-5)
    if result['mesh_matrix_error'] > 1e-9 or result['export_matrix_error'] > 1e-9 or render_error > 3e-5:
        raise AssertionError(f'control mesh/export or SCAD render grounding failed: {result}')
    if kind is ChildMotionControl:
        if result['scad_matrix_error'] > 1e-9:
            raise AssertionError('original-style child SCAD lost motion')
    elif not np.allclose(scad_frame, translation(SEAT), atol=1e-12, rtol=0):
        raise AssertionError('root SCAD omission finding changed; reassess installed framework')
    return result


def reproduce(tag):
    logging.disable(logging.INFO)
    EVIDENCE.mkdir(exist_ok=True)
    destination = EVIDENCE / f'{tag}-finding.json'
    if destination.exists():
        raise AssertionError('refusing to replace an existing finding')
    cases = {}
    for name, state in STATES.items():
        for kind, label in ((RootMotionControl, 'root'), (ChildMotionControl, 'child')):
            cases[f'{label}:{name}'] = probe(f'{tag}-{label}-{name}', kind, state)
    cases['unoptimized:compound'] = probe(f'{tag}-unoptimized-compound', UnoptimizedRootMotionControl, STATES['compound'])
    export_live, export_path = (EVIDENCE / f'{tag}-{suffix}' for suffix in ('export-live', 'export'))
    if export_live.exists() or export_path.exists():
        raise AssertionError('refusing to replace a standalone export witness')
    command = [CLI, 'export', 'simulation.tools.check_frame_migration:RootMotionControl',
               '--no-widget', '-o', str(export_path)]
    exported = run(command, EVIDENCE / f'{tag}-export.log',
                   {**os.environ, 'SOLID_BUILD_DIR': str(export_live)})
    document = json.loads((export_path / 'manifest.json').read_text())
    export_errors = {name: float(np.abs(publication_frames(document, state)['plate']
                                       - body_pose(state) @ translation(SEAT)).max())
                     for name, state in STATES.items()}
    if max(export_errors.values()) > 1e-9:
        raise AssertionError('actual standalone export disagrees with analytic world pose')
    result = dict(recorded_framework_pin=RECORDED_FRAMEWORK_PIN, pin_is_dynamically_detected=False,
                  finding='root own motion omitted from generated OpenSCAD',
                  scope='tested scalar/root-motion route only; no universal workaround impossibility',
                  cases=cases, standalone_export=exported, standalone_export_matrix_errors=export_errors,
                  standalone_export_version=document['version'],
                  rendered_bounds_tolerance_note='binary-STL float32 output; diagnostic bounds only, not exact geometry certification')
    destination.write_text(json.dumps(result, indent=2) + '\n')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=('reproduce',))
    parser.add_argument('tag', help='distinct ignored evidence prefix; never overwrites')
    args = parser.parse_args()
    result = reproduce(args.tag)
    print(json.dumps(dict(evidence=str(EVIDENCE / f'{args.tag}-finding.json'),
                          finding=result['finding'],
                          cases={name: {key: case[key] for key in (
                              'mesh_matrix_error', 'export_matrix_error', 'scad_matrix_error',
                              'rendered_bounds_vs_world_error_mm')}
                                 for name, case in result['cases'].items()}), indent=2))


if __name__ == '__main__':
    main()
