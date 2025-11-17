import {useEffect} from 'react';
import {useHistory} from '@docusaurus/router';

export default function Home() {
  const history = useHistory();

  useEffect(() => {
    // Redirect to intro documentation
    history.replace('/docs/intro');
  }, [history]);

  // Show nothing while redirecting
  return null;
}
