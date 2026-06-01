import { useEffect, useState } from 'react';
import {
  Box, Grid, Card, CardContent, Typography, Chip,
  CircularProgress, Alert, Table, TableBody, TableCell,
  TableContainer, TableHead, TableRow, Paper
} from '@mui/material';
import InventoryIcon from '@mui/icons-material/Inventory';
import PeopleIcon from '@mui/icons-material/People';
import ShoppingCartIcon from '@mui/icons-material/ShoppingCart';
import WarningAmberIcon from '@mui/icons-material/WarningAmber';
import { dashboardService } from '../services/api';

const StatCard = ({ title, value, icon, color, subtitle }) => (
  <Card elevation={0} sx={{ border: '1px solid #e2e8f0', borderRadius: 3, height: '100%' }}>
    <CardContent sx={{ p: 3 }}>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
        <Box>
          <Typography variant="body2" sx={{ color: '#64748b', mb: 1, fontWeight: 500 }}>{title}</Typography>
          <Typography variant="h3" sx={{ fontWeight: 700, color: '#0f172a', lineHeight: 1 }}>{value}</Typography>
          {subtitle && <Typography variant="caption" sx={{ color: '#94a3b8', mt: 0.5, display: 'block' }}>{subtitle}</Typography>}
        </Box>
        <Box sx={{
          width: 48, height: 48, borderRadius: 2,
          bgcolor: `${color}18`, display: 'flex', alignItems: 'center', justifyContent: 'center'
        }}>
          <Box sx={{ color }}>{icon}</Box>
        </Box>
      </Box>
    </CardContent>
  </Card>
);

export default function Dashboard() {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    dashboardService.getStats()
      .then(setStats)
      .catch(e => setError(e.message))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <Box sx={{ display: 'flex', justifyContent: 'center', mt: 8 }}><CircularProgress /></Box>;
  if (error) return <Alert severity="error">{error}</Alert>;

  return (
    <Box>
      <Typography variant="h5" sx={{ fontWeight: 700, color: '#0f172a', mb: 3 }}>Overview</Typography>

      <Grid container spacing={2.5} sx={{ mb: 4 }}>
        <Grid item xs={12} sm={6} lg={3}>
          <StatCard title="Total Products" value={stats.total_products} icon={<InventoryIcon />} color="#6366f1" subtitle="In catalog" />
        </Grid>
        <Grid item xs={12} sm={6} lg={3}>
          <StatCard title="Total Customers" value={stats.total_customers} icon={<PeopleIcon />} color="#10b981" subtitle="Registered" />
        </Grid>
        <Grid item xs={12} sm={6} lg={3}>
          <StatCard title="Total Orders" value={stats.total_orders} icon={<ShoppingCartIcon />} color="#f59e0b" subtitle="All time" />
        </Grid>
        <Grid item xs={12} sm={6} lg={3}>
          <StatCard title="Low Stock" value={stats.low_stock_count} icon={<WarningAmberIcon />} color="#ef4444" subtitle="≤10 units remaining" />
        </Grid>
      </Grid>

      {stats.low_stock_products.length > 0 && (
        <Card elevation={0} sx={{ border: '1px solid #e2e8f0', borderRadius: 3 }}>
          <CardContent sx={{ p: 3 }}>
            <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mb: 2 }}>
              <WarningAmberIcon sx={{ color: '#ef4444', fontSize: 20 }} />
              <Typography variant="subtitle1" sx={{ fontWeight: 600, color: '#0f172a' }}>Low Stock Alerts</Typography>
            </Box>
            <TableContainer>
              <Table size="small">
                <TableHead>
                  <TableRow>
                    <TableCell sx={{ fontWeight: 600, color: '#475569' }}>Product</TableCell>
                    <TableCell sx={{ fontWeight: 600, color: '#475569' }}>SKU</TableCell>
                    <TableCell align="right" sx={{ fontWeight: 600, color: '#475569' }}>Quantity</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {stats.low_stock_products.map(p => (
                    <TableRow key={p.id}>
                      <TableCell>{p.name}</TableCell>
                      <TableCell><Chip label={p.sku} size="small" sx={{ fontSize: 11 }} /></TableCell>
                      <TableCell align="right">
                        <Chip
                          label={p.quantity}
                          size="small"
                          color={p.quantity === 0 ? 'error' : 'warning'}
                          sx={{ fontWeight: 700, minWidth: 40 }}
                        />
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </TableContainer>
          </CardContent>
        </Card>
      )}
    </Box>
  );
}
