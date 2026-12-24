"""分支方向预测小实验。Python 3，无第三方依赖。"""
import csv
from pathlib import Path

BASE = Path(__file__).resolve().parent
CONFIG = [(1, 128), (2, 64), (2, 128), (1, 64)]

def events(m, order="AB", same=False):
    """生成一轮。m 是在 64 项表中发生冲突的分支对数。"""
    for t in range(8):
        for j in range(16):
            a = int(t < 7)
            b = a if same else 1-a
            pair = [(4*j, a), (4*(j+64 if j < m else j+32), b)]
            yield from (pair if order == "AB" else reversed(pair))

def simulate(bits, size, trace, initial=None):
    # 1 位表初始不跳转，2 位表初始弱不跳转。
    high = (1 << bits)-1
    start = bits-1 if initial is None else initial
    table = [start]*size
    correct = 0
    for cycle in range(17):  # 先预热一轮，再统计 16 轮
        for pc, actual in trace:
            index = (pc//4) % size
            old = table[index]
            guess = old >= (1 << (bits-1))
            if cycle > 0 and guess == actual:
                correct += 1
            table[index] = min(high, old+1) if actual else max(0, old-1)
    return correct

def run():
    rows = []
    for name, order, same, init in [
        ("AB", "AB", False, 1), ("BA", "BA", False, 1),
        ("same", "AB", True, 1), ("strongN", "AB", False, 0),
        ("weakT", "AB", False, 2), ("strongT", "AB", False, 3)]:
        for m in range(17):
            trace = list(events(m,order,same))
            assert len(trace)==256 and len(set(pc for pc,_ in trace))==32
            for bits,size in CONFIG:
                state = init if bits==2 else 0
                hits = simulate(bits,size,trace,state)
                rows.append([name,m,bits,size,state,4096,hits,4096-hits,hits*100/4096])
    with (BASE/'results.csv').open('w',newline='',encoding='utf-8') as f:
        writer=csv.writer(f)
        writer.writerow(['case','pairs','bits','entries','initial','total','correct','wrong','accuracy_pct'])
        writer.writerows(rows)
    print('m     1bit/128     2bit/64     2bit/128     1bit/64')
    for i in range(17):
        print(f'{i:2}',*(f'{r[-1]:11.4f}%' for r in rows[4*i:4*i+4]))
    for i in range(6):
        print(rows[68*i+65])
    print('rows:',len(rows))

if __name__=='__main__':
    run()
