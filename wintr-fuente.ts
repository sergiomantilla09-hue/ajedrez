// Puente: expone las reglas de clasificación de WintrChess (GPL-3.0, github.com/wintrcat/wintrchess) a la app
import { Chess } from "chess.js";
import { considerBrilliantClassification } from "@/lib/reporter/classification/brilliant";
import { considerCriticalClassification } from "@/lib/reporter/classification/critical";
import { getSubjectiveEvaluation } from "@/lib/utils/chess";
import { adaptPieceColour } from "@/constants/PieceColour";
type Ev = { type: "centipawn" | "mate", value: number };
function nodes(prevFen: string, uci: string, prevEv: Ev, curEv: Ev, secondEv?: Ev) {
  const board = new Chess(prevFen), after = new Chess(prevFen);
  const playedMove = after.move({ from: uci.slice(0, 2), to: uci.slice(2, 4), promotion: uci[4] || undefined } as any);
  const col = adaptPieceColour(playedMove.color);
  const previous: any = { board, evaluation: prevEv, topMove: playedMove,
    secondTopLine: secondEv ? { evaluation: secondEv } : undefined,
    secondSubjectiveEvaluation: secondEv ? getSubjectiveEvaluation(secondEv as any, col) : undefined };
  const current: any = { board: after, playedMove, evaluation: curEv, subjectiveEvaluation: getSubjectiveEvaluation(curEv as any, col) };
  return { previous, current };
}
(globalThis as any).Wintr = {
  brilliant(prevFen: string, uci: string, prevEv: Ev, curEv: Ev, secondEv?: Ev) {
    try { const { previous, current } = nodes(prevFen, uci, prevEv, curEv, secondEv); return considerBrilliantClassification(previous, current); } catch (e) { return false; }
  },
  critical(prevFen: string, uci: string, prevEv: Ev, curEv: Ev, secondEv?: Ev) {
    try { const { previous, current } = nodes(prevFen, uci, prevEv, curEv, secondEv); return considerCriticalClassification(previous, current); } catch (e) { return false; }
  }
};
