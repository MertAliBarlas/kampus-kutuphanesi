import { Link } from 'react-router';
import type { Kitap } from '../tipler';

export function KitapKarti({ kitap }: { kitap: Kitap }) {
  const rafta = kitap.raftaSayisi > 0;
  return (
    <li className="kart">
      <span className="kategori">{kitap.kategori}</span>
      <h2>
        <Link to={`/kitaplar/${kitap.id}`}>{kitap.baslik}</Link>
      </h2>
      <p>
        {kitap.yazar}, {kitap.yayinYili}
      </p>
      <span className={`rozet ${rafta ? 'olumlu' : 'notr'}`}>
        {rafta ? `${kitap.raftaSayisi} nüsha rafta` : 'Rafta yok'}
      </span>
    </li>
  );
}
