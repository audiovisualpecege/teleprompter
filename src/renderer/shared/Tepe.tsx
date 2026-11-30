/**
 * O Tepê, mascote do programa, nas telas de controle (nunca nas saídas de TP).
 * As poses são recortadas da arte original por `scripts/recortar-mascote.py`, com um
 * contorno Areia para o traço roxo escuro aparecer sobre o fundo Noite.
 */
import acenando from './assets/tepe/acenando.png';
import joinha from './assets/tepe/joinha.png';
import megafone from './assets/tepe/megafone.png';
import pensando from './assets/tepe/pensando.png';
import principal from './assets/tepe/principal.png';
import roteiro from './assets/tepe/roteiro.png';
import tranquilo from './assets/tepe/tranquilo.png';

const POSES = { principal, acenando, pensando, roteiro, tranquilo, megafone, joinha } as const;

export type TepePose = keyof typeof POSES;

export interface TepeProps {
  pose: TepePose;
  /** Altura em px; a largura segue a proporção da pose. */
  height: number;
  className?: string;
}

/** Ilustração decorativa: os leitores de tela a ignoram. */
export function Tepe({ pose, height, className }: TepeProps) {
  return (
    <img
      className={className ? `tp-tepe ${className}` : 'tp-tepe'}
      src={POSES[pose]}
      alt=""
      aria-hidden="true"
      draggable={false}
      data-pose={pose}
      style={{ height }}
    />
  );
}
