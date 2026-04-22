import { useState, useEffect } from 'react';

export const useResponsive = () => {
  const [size, setSize] = useState({
    width: window.innerWidth,
    isMobile: window.innerWidth < 768,
    isDesktop: window.innerWidth >= 1024,
  });

  useEffect(() => {
    const handleResize = () => setSize({
      width: window.innerWidth,
      isMobile: window.innerWidth < 768,
      isDesktop: window.innerWidth >= 1024,
    });
    window.addEventListener('resize', handleResize);
    return () => window.removeEventListener('resize', handleResize);
  }, []);

  return size;
};