import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Box, Button, TextField, Dialog, DialogTitle, DialogContent,
  DialogActions, Table, TableBody, TableCell, TableContainer,
  TableHead, TableRow, IconButton, Typography, Chip,
  CircularProgress, Alert, Card, CardContent, Select,
  MenuItem, FormControl, InputLabel, Autocomplete, Divider
} from '@mui/material';
import AddIcon from '@mui/icons-material/Add';
import DeleteIcon from '@mui/icons-material/Delete';
import VisibilityIcon from '@mui/icons-material/Visibility';
import AddCircleOutlineIcon from '@mui/icons-material/AddCircleOutlined';
import RemoveCircleOutlineIcon from '@mui/icons-material/RemoveCircleOutlined';
import { orderService, customerService, productService } from '../services/api';
import toast from 'react-hot-toast';

const STATUS_COLOR = { pending: 'warning', confirmed: 'success', cancelled: 'error' };

export default function Orders() {
  const [orders, setOrders] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [dialogOpen, setDialogOpen] = useState(false);
  const [customers, setCustomers] = useState([]);
  const [products, setProducts] = useState([]);
  const [selectedCustomer, setSelectedCustomer] = useState(null);
  const [items, setItems] = useState([{ product: null, quantity: 1 }]);
  const [saving, setSaving] = useState(false);
  const [formError, setFormError] = useState('');
  const navigate = useNavigate();

  const load = () => {
    setLoading(true);
    orderService.getAll().then(setOrders).catch(e => setError(e.message)).finally(() => setLoading(false));
  };

  const loadFormData = () => {
    Promise.all([customerService.getAll(), productService.getAll()])
      .then(([c, p]) => { setCustomers(c); setProducts(p); });
  };

  useEffect(() => { load(); }, []);

  const openCreate = () => {
    setSelectedCustomer(null);
    setItems([{ product: null, quantity: 1 }]);
    setFormError('');
    loadFormData();
    setDialogOpen(true);
  };

  const addItem = () => setItems(i => [...i, { product: null, quantity: 1 }]);
  const removeItem = (idx) => setItems(i => i.filter((_, ii) => ii !== idx));
  const updateItem = (idx, key, val) => setItems(i => i.map((item, ii) => ii === idx ? { ...item, [key]: val } : item));

  const total = items.reduce((sum, item) => {
    if (item.product && item.quantity > 0) return sum + item.product.price * item.quantity;
    return sum;
  }, 0);

  const handleCreate = async () => {
    if (!selectedCustomer) { setFormError('Please select a customer'); return; }
    if (items.some(i => !i.product || i.quantity < 1)) { setFormError('All items need a product and valid quantity'); return; }
    setSaving(true);
    try {
      await orderService.create({
        customer_id: selectedCustomer.id,
        items: items.map(i => ({ product_id: i.product.id, quantity: i.quantity }))
      });
      toast.success('Order created');
      setDialogOpen(false);
      load();
    } catch (e) {
      setFormError(e.message);
    } finally {
      setSaving(false);
    }
  };

  const handleDelete = async (id) => {
    if (!window.confirm('Cancel this order?')) return;
    try {
      await orderService.delete(id);
      toast.success('Order cancelled');
      load();
    } catch (e) {
      toast.error(e.message);
    }
  };

  return (
    <Box>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
        <Typography variant="h5" sx={{ fontWeight: 700, color: '#0f172a' }}>Orders</Typography>
        <Button variant="contained" startIcon={<AddIcon />} onClick={openCreate}
          sx={{ bgcolor: '#f59e0b', color: '#fff', '&:hover': { bgcolor: '#d97706' }, borderRadius: 2 }}>
          Create Order
        </Button>
      </Box>

      <Card elevation={0} sx={{ border: '1px solid #e2e8f0', borderRadius: 3 }}>
        <CardContent sx={{ p: 2.5 }}>
          {error && <Alert severity="error" sx={{ mb: 2 }}>{error}</Alert>}
          {loading ? <Box sx={{ display: 'flex', justifyContent: 'center', py: 4 }}><CircularProgress /></Box> : (
            <TableContainer>
              <Table>
                <TableHead>
                  <TableRow sx={{ '& th': { fontWeight: 600, color: '#475569', bgcolor: '#f8fafc' } }}>
                    <TableCell>Order #</TableCell>
                    <TableCell>Customer ID</TableCell>
                    <TableCell align="right">Total</TableCell>
                    <TableCell>Status</TableCell>
                    <TableCell>Date</TableCell>
                    <TableCell align="right">Actions</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {orders.length === 0 ? (
                    <TableRow><TableCell colSpan={6} align="center" sx={{ py: 4, color: '#94a3b8' }}>No orders yet</TableCell></TableRow>
                  ) : orders.map(o => (
                    <TableRow key={o.id} hover>
                      <TableCell sx={{ fontWeight: 600, color: '#6366f1' }}>#{o.id}</TableCell>
                      <TableCell>Customer #{o.customer_id}</TableCell>
                      <TableCell align="right" sx={{ fontWeight: 600 }}>${parseFloat(o.total_amount).toFixed(2)}</TableCell>
                      <TableCell>
                        <Chip label={o.status} size="small" color={STATUS_COLOR[o.status] || 'default'} sx={{ fontWeight: 600, textTransform: 'capitalize' }} />
                      </TableCell>
                      <TableCell sx={{ color: '#94a3b8', fontSize: 13 }}>
                        {new Date(o.created_at).toLocaleDateString()}
                      </TableCell>
                      <TableCell align="right">
                        <IconButton size="small" onClick={() => navigate(`/orders/${o.id}`)} sx={{ color: '#6366f1' }}><VisibilityIcon fontSize="small" /></IconButton>
                        <IconButton size="small" onClick={() => handleDelete(o.id)} sx={{ color: '#ef4444' }}><DeleteIcon fontSize="small" /></IconButton>
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </TableContainer>
          )}
        </CardContent>
      </Card>

      <Dialog open={dialogOpen} onClose={() => setDialogOpen(false)} maxWidth="sm" fullWidth>
        <DialogTitle sx={{ fontWeight: 600 }}>Create Order</DialogTitle>
        <DialogContent sx={{ pt: '16px !important', display: 'flex', flexDirection: 'column', gap: 2 }}>
          {formError && <Alert severity="error">{formError}</Alert>}
          <Autocomplete
            options={customers}
            getOptionLabel={c => `${c.full_name} (${c.email})`}
            value={selectedCustomer}
            onChange={(_, v) => setSelectedCustomer(v)}
            renderInput={(params) => <TextField {...params} label="Customer" fullWidth />}
          />
          <Divider />
          <Typography variant="subtitle2" sx={{ fontWeight: 600, color: '#475569' }}>Order Items</Typography>
          {items.map((item, idx) => (
            <Box key={idx} sx={{ display: 'flex', gap: 1.5, alignItems: 'center' }}>
              <Autocomplete
                sx={{ flex: 1 }}
                options={products}
                getOptionLabel={p => `${p.name} ($${p.price}) — ${p.quantity} left`}
                value={item.product}
                onChange={(_, v) => updateItem(idx, 'product', v)}
                renderInput={(params) => <TextField {...params} label="Product" size="small" />}
              />
              <TextField
                label="Qty" type="number" size="small" value={item.quantity}
                onChange={e => updateItem(idx, 'quantity', parseInt(e.target.value) || 1)}
                inputProps={{ min: 1 }} sx={{ width: 80 }}
              />
              {items.length > 1 && (
                <IconButton size="small" onClick={() => removeItem(idx)} sx={{ color: '#ef4444' }}>
                  <RemoveCircleOutlineIcon />
                </IconButton>
              )}
            </Box>
          ))}
          <Button startIcon={<AddCircleOutlineIcon />} onClick={addItem} variant="outlined" size="small" sx={{ alignSelf: 'flex-start' }}>
            Add Item
          </Button>
          {total > 0 && (
            <Box sx={{ bgcolor: '#f8fafc', border: '1px solid #e2e8f0', borderRadius: 2, p: 2 }}>
              <Typography variant="subtitle1" sx={{ fontWeight: 700, color: '#0f172a' }}>
                Estimated Total: ${total.toFixed(2)}
              </Typography>
            </Box>
          )}
        </DialogContent>
        <DialogActions sx={{ p: 2.5 }}>
          <Button onClick={() => setDialogOpen(false)}>Cancel</Button>
          <Button variant="contained" onClick={handleCreate} disabled={saving}
            sx={{ bgcolor: '#f59e0b', color: '#fff', '&:hover': { bgcolor: '#d97706' } }}>
            {saving ? 'Creating...' : 'Create Order'}
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
}
