class lab_service {
  package { 'nginx':
    ensure => installed,
  }

  file { '/etc/nginx/sites-available/lab-service.conf':
    ensure  => file,
    source  => 'puppet:///modules/lab_service/lab-service-nginx.conf',
    owner   => 'root',
    group   => 'root',
    mode    => '0644',
    require => Package['nginx'],
  }

  file { '/etc/nginx/sites-enabled/lab-service.conf':
    ensure  => link,
    target  => '/etc/nginx/sites-available/lab-service.conf',
    require => File['/etc/nginx/sites-available/lab-service.conf'],
  }

  file { '/etc/nginx/sites-enabled/default':
    ensure => absent,
  }

  file { '/var/www/html/index.html':
    ensure  => file,
    source  => 'puppet:///modules/lab_service/index.html',
    owner   => 'www-data',
    group   => 'www-data',
    mode    => '0644',
    require => Package['nginx'],
  }

  service { 'nginx':
    ensure    => running,
    enable    => true,
    require   => [
      Package['nginx'],
      File['/etc/nginx/sites-enabled/lab-service.conf'],
      File['/etc/nginx/sites-enabled/default'],
    ],
    subscribe => [
      File['/var/www/html/index.html'],
      File['/etc/nginx/sites-available/lab-service.conf'],
    ],
  }

  service { 'apache2':
    ensure => running,
    enable => true,
  }
}
