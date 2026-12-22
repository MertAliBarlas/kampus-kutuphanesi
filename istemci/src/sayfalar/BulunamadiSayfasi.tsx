import { Link } from 'react-router';

export function BulunamadiSayfasi() {
  return (
    <>
      <h1>Sayfa bulunamadı</h1>
      <p>
        <Link to="/">Kataloğa dön</Link>
      </p>
    </>
  );
}
